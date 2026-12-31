# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""High-level `CotBotHead` session manager with auth, capability discovery, state sync & commands."""

from __future__ import annotations

import asyncio
import base64
import json
import os
import threading
from pathlib import Path
from typing import Any

import protocol_constants as PC
from cotbot_head.client import CotBotAPIError, CotBotHeadClient
from cotbot_head.ws_client import CotBotHeadWSClient

from .state import HeadState, ImuReading
from .video import VideoStreamReader


class CotBotHead:
    """Ergonomic, thread-safe host interface to any CotBot Head (`mcu-mod`, `ard-mod`, or `sim`).

    Works identically over USB-NCM Ethernet (`http://10.42.0.2:8080`) or Wi-Fi
    (`http://cotbot-head.local:8080`) with zero ROS 2 dependency.
    """

    def __init__(
        self,
        base_url: str = f"http://{PC.USB_HEAD_IP}:{PC.HTTP_PORT}",
        *,
        token: str | None = None,
        auth_scheme: str = "bearer",
        timeout_s: float = 5.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.token = token if token is not None else os.environ.get("COTBOT_API_TOKEN")
        self.client = CotBotHeadClient(self.base_url, token=self.token, auth_scheme=auth_scheme, timeout_s=timeout_s)
        self.state = HeadState()

        self._ws_thread: threading.Thread | None = None
        self._ws_loop: asyncio.AbstractEventLoop | None = None
        self._ws_stop = threading.Event()
        self._ws_client: CotBotHeadWSClient | None = None

    # --- Connection & Lifecycle ---
    def connect(
        self,
        *,
        start_telemetry: bool = True,
        watchdog_ms: int = 1500,
        motion_hz: int = 20,
        imu_hz: int = 20,
        tof_hz: int = 5,
        radar_hz: int = 2,
        audio_hz: int = 5,
    ) -> dict[str, Any]:
        """Authenticate, identify head type & capabilities, load initial state, and start live WS telemetry."""
        who = self.client.whoami()
        info = self.client.info()
        caps = self.client.capabilities(refresh=True)
        health = self.client.health()
        snap = self.client.sensors_snapshot()
        disp = self.client.display_state()
        cam = self.client.get_camera_config()
        aud = self.client.get_audio_config()

        self.state.update("role", who.get("role", "viewer"))
        self.state.update("info", info)
        self.state.update("capabilities", caps)
        self.state.update("health", health)
        self.state.update("display", disp)
        self.state.update("camera", cam)
        self.state.update("audio", aud)
        self.state.apply_sensor_snapshot(snap)
        self.state.update("connected", True)

        if start_telemetry:
            self.start_telemetry_stream(
                watchdog_ms=watchdog_ms,
                motion_hz=motion_hz,
                imu_hz=imu_hz,
                tof_hz=tof_hz,
                radar_hz=radar_hz,
                audio_hz=audio_hz,
            )
        return caps

    def close(self) -> None:
        self.stop_telemetry_stream()
        self.state.update("connected", False)

    def __enter__(self) -> "CotBotHead":
        self.connect()
        return self

    def __exit__(self, *_exc: Any) -> None:
        self.close()

    # --- Background WebSocket Telemetry & Automatic Heartbeat ---
    def start_telemetry_stream(
        self,
        *,
        watchdog_ms: int = 1500,
        motion_hz: int = 20,
        imu_hz: int = 20,
        tof_hz: int = 5,
        radar_hz: int = 2,
        audio_hz: int = 5,
    ) -> None:
        if self._ws_thread is not None and self._ws_thread.is_alive():
            return
        self._ws_stop.clear()
        ws_url = self.base_url.replace("http://", "ws://").replace("https://", "wss://") + "/v1/ws"

        def _runner() -> None:
            loop = asyncio.new_event_loop()
            self._ws_loop = loop
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(
                    self._ws_main(ws_url, watchdog_ms, motion_hz, imu_hz, tof_hz, radar_hz, audio_hz)
                )
            finally:
                self.state.update("ws_connected", False)
                loop.close()
                self._ws_loop = None

        self._ws_thread = threading.Thread(target=_runner, name="cotbot-ws-telemetry", daemon=True)
        self._ws_thread.start()

    def stop_telemetry_stream(self) -> None:
        self._ws_stop.set()
        if self._ws_thread is not None:
            self._ws_thread.join(timeout=2.5)
            self._ws_thread = None

    async def _ws_main(
        self,
        ws_url: str,
        watchdog_ms: int,
        motion_hz: int,
        imu_hz: int,
        tof_hz: int,
        radar_hz: int,
        audio_hz: int,
    ) -> None:
        ws = CotBotHeadWSClient(ws_url, token=self.token)
        self._ws_client = ws
        hb_interval = max(0.1, (watchdog_ms / 1000.0) * 0.4)
        try:
            await ws.connect()
            self.state.update("ws_connected", True)
            await ws.send("hello", {
                "client_name": "cotbot-host-sdk",
                "protocol_version": PC.PROTOCOL_VERSION,
                "watchdog_ms": watchdog_ms,
            })
            await ws.send("sensors.subscribe", {
                "motion_hz": motion_hz,
                "imu_hz": imu_hz,
                "tof_hz": tof_hz,
                "radar_hz": radar_hz,
                "audio_hz": audio_hz,
            })

            async def _heartbeat() -> None:
                while not self._ws_stop.is_set():
                    await asyncio.sleep(hb_interval)
                    if not self._ws_stop.is_set():
                        await ws.send("heartbeat")

            hb_task = asyncio.create_task(_heartbeat())
            try:
                while not self._ws_stop.is_set():
                    try:
                        msg = await ws.recv(timeout_s=0.25)
                    except asyncio.TimeoutError:
                        continue
                    self._dispatch_ws_msg(msg)
            finally:
                hb_task.cancel()
                try:
                    await hb_task
                except asyncio.CancelledError:
                    pass
        except Exception as exc:
            self.state.update("ws_error", {"message": str(exc)})
        finally:
            await ws.close()
            self._ws_client = None

    def _dispatch_ws_msg(self, msg: dict[str, Any]) -> None:
        mtype = msg.get("type", "")
        payload = msg.get("payload") or {}
        if mtype == "telemetry.motion":
            self.state.update("motion", payload)
        elif mtype == "telemetry.imu":
            self.state.update("imu", payload)
        elif mtype == "telemetry.tof":
            self.state.update("tof", payload)
        elif mtype == "telemetry.radar":
            self.state.update("radar", payload)
        elif mtype == "telemetry.audio":
            self.state.update("audio_telemetry", payload)
        elif mtype.startswith("event."):
            self.state.update(mtype, payload)

    # --- Identity, Capabilities & IMU Helpers ---
    def summary(self) -> dict[str, Any]:
        """Concise overview of connected head variant, cameras, LCD, IMU processing source & storage."""
        caps = self.state.capabilities or self.client.capabilities()
        imu_c = caps.get("sensors", {}).get("imu", {})
        return {
            "device_id": self.state.info.get("device_id"),
            "head_variant": caps.get("head_variant"),
            "protocol_version": caps.get("protocol_version"),
            "firmware_version": self.state.info.get("firmware_version"),
            "role": self.state.role,
            "cameras": [c["id"] for c in caps.get("cameras", [])],
            "stereo": caps.get("stereo", {}).get("supported", False),
            "display": f"{caps.get('display', {}).get('width')}x{caps.get('display', {}).get('height')}",
            "imu_model": imu_c.get("model"),
            "imu_processing_source": imu_c.get("processing_source"),
            "imu_modes": imu_c.get("data_modes_supported", []),
            "can_fd": caps.get("sensors", {}).get("can_fd", False),
            "storage_available": caps.get("storage", {}).get("available", False),
        }

    def get_imu(self, *, refresh: bool = False) -> ImuReading | None:
        if refresh or self.state.imu is None:
            snap = self.client.sensors_snapshot()
            self.state.apply_sensor_snapshot(snap)
        return self.state.imu

    def set_imu_mode(self, mode: str) -> dict[str, Any]:
        resp = self.client.set_sensors_config(imu_mode=mode)
        self.state.update("capabilities", self.client.capabilities(refresh=True))
        self.state.apply_sensor_snapshot(self.client.sensors_snapshot())
        return resp

    def refresh_sensors(self) -> dict[str, Any]:
        snap = self.client.sensors_snapshot()
        self.state.apply_sensor_snapshot(snap)
        return snap

    # --- Motion Commands ---
    def look_at(
        self,
        pan_deg: float | None = None,
        tilt_deg: float | None = None,
        *,
        max_vel_deg_s: float = 120.0,
        acc_deg_s2: float = 250.0,
        eye_first_gaze: bool = True,
    ) -> dict[str, Any]:
        st = self.client.set_motion_target(
            pan_deg=pan_deg,
            tilt_deg=tilt_deg,
            max_vel_deg_s=max_vel_deg_s,
            acc_deg_s2=acc_deg_s2,
            eye_first_gaze=eye_first_gaze,
        )
        self.state.update("motion", st)
        return st

    def set_motion_mode(self, mode: str) -> dict[str, Any]:
        st = self.client.set_motion_mode(mode)
        self.state.update("motion", st)
        return st

    def park(self) -> dict[str, Any]:
        return self.set_motion_mode("park")

    def stop_motion(self) -> dict[str, Any]:
        st = self.client.stop_motion()
        self.state.update("motion", st)
        return st

    def play_motion(
        self,
        *,
        asset: str | None = None,
        keyframes: list[dict[str, Any]] | None = None,
        loop: bool = False,
    ) -> dict[str, Any]:
        return self.client.play_motion(asset=asset, keyframes=keyframes, loop=loop)

    # --- Display Commands ---
    def show_face(self, expression: str = "neutral", *, gaze_x: float = 0.0, gaze_y: float = 0.0) -> dict[str, Any]:
        st = self.client.display_face(expression, gaze_x=gaze_x, gaze_y=gaze_y)
        self.state.update("display", st)
        return st

    def show_text(self, body: str, *, title: str | None = None, layer: str = "base", ttl_ms: int = 0) -> dict[str, Any]:
        st = self.client.display_text(body, title=title, layer=layer, ttl_ms=ttl_ms)
        self.state.update("display", st)
        return st

    def show_camera(self, source: str = "cam0", *, mirror: bool = True, tof_overlay: bool = False) -> dict[str, Any]:
        st = self.client.display_camera(source, mirror=mirror, tof_overlay=tof_overlay)
        self.state.update("display", st)
        return st

    def show_image_file(self, path: str | Path, *, upload_name: str | None = None, fit: str = "contain") -> dict[str, Any]:
        p = Path(path)
        raw = p.read_bytes()
        if self.state.storage_available:
            name = upload_name or p.name
            self.client.upload_asset("images", name, raw)
            st = self.client.display_image(asset=name, fit=fit)
        else:
            st = self.client.display_image(data_b64=base64.b64encode(raw).decode("ascii"), fit=fit)
        self.state.update("display", st)
        return st

    def play_animation_file(self, path: str | Path, *, upload_name: str | None = None, loop: bool = True, fps: float = 30.0) -> dict[str, Any]:
        p = Path(path)
        name = upload_name or p.name
        self.client.upload_asset("animations", name, p.read_bytes())
        st = self.client.display_animation(name, loop=loop, fps=fps)
        self.state.update("display", st)
        return st

    def set_hud(self, *, show_hud: bool | None = None, brightness_pct: int | None = None, power_on: bool | None = None) -> dict[str, Any]:
        st = self.client.display_hud(show_hud=show_hud, brightness_pct=brightness_pct, power_on=power_on)
        self.state.update("display", st)
        return st

    # --- Camera & Video Streams ---
    def configure_camera(self, **kwargs: Any) -> dict[str, Any]:
        cfg = self.client.set_camera_config(**kwargs)
        self.state.update("camera", cfg)
        return cfg

    def capture_jpeg(self, camera_id: str = "cam0", *, save_as: str | None = None) -> bytes | dict[str, Any]:
        return self.client.capture_snapshot(camera_id, save_as=save_as)

    def open_video_stream(self, camera_id: str = "cam0", *, prefer_rtsp: bool = True, target_fps: float = 15.0) -> VideoStreamReader:
        caps = self.state.capabilities or self.client.capabilities()
        rtsp_url = None
        if camera_id == "stereo_sbs":
            rtsp_url = caps.get("stereo", {}).get("sbs_rtsp_url")
        else:
            for c in caps.get("cameras", []):
                if c["id"] == camera_id:
                    rtsp_url = c.get("rtsp_url")
                    break
        return VideoStreamReader(
            self.client,
            camera_id=camera_id,
            rtsp_url=rtsp_url,
            prefer_rtsp=prefer_rtsp,
            snapshot_fps=target_fps,
        )

    # --- Audio & Storage ---
    def play_audio_file(self, path: str | Path, *, upload_name: str | None = None, volume: float | None = None, loop: bool = False) -> dict[str, Any]:
        p = Path(path)
        name = upload_name or p.name
        self.client.upload_asset("audio", name, p.read_bytes())
        return self.client.play_audio(name, volume=volume, loop=loop)

    def stop_audio(self) -> dict[str, Any]:
        return self.client.stop_audio()

    def upload_file(self, namespace: str, name: str, data: bytes) -> dict[str, Any]:
        return self.client.upload_asset(namespace, name, data)

    def list_files(self, namespace: str) -> list[dict[str, Any]]:
        return self.client.list_assets(namespace)

    def delete_file(self, namespace: str, name: str) -> dict[str, Any]:
        return self.client.delete_asset(namespace, name)

    def send_can(self, arb_id: int, data_hex: str) -> dict[str, Any]:
        return self.client.send_can(arb_id, data_hex)

    def rotate_token(self, new_token: str, *, role: str = "admin") -> dict[str, Any]:
        resp = self.client.rotate_token(new_token, role=role)
        if role == "admin":
            self.token = new_token
        return resp
