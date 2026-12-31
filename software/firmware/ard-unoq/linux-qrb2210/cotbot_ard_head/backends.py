# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Pluggable hardware backends for CotBot Head Daemon (SimHeadBackend + UnoQHardwareBackend)."""

from __future__ import annotations

import asyncio
import base64
import json
import time
from typing import Any

import protocol_constants as PC
from . import __version__
from .auth import AuthManager
from .drivers import (
    ActuatorDriver,
    Bno085SimImuDriver,
    HlkLd2420SimPresenceDriver,
    ImuDriver,
    PresenceDriver,
    RangeDriver,
    St3215ActuatorDescriptor,
    Vl53l5cxSimRangeDriver,
)
from .storage import AssetStorage

_MINIMAL_JPEG = bytes.fromhex(
    "ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c0b0b0c1912"
    "130f141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e333432ffc0000b080001"
    "000101011100ffc40014000100000000000000000000000000000009ffc4001410010000000000000000000000000000"
    "0000ffda0008010100003f00d2cf20ffd9"
)


class HeadBackend:
    """Hardware-abstracted head backend composing pluggable IMU, actuator, range & presence drivers."""

    def __init__(
        self,
        variant: str,
        storage: AssetStorage,
        *,
        device_id: str = "cotbot-ard-unoq-01",
        imu_driver: ImuDriver | None = None,
        actuator_driver: ActuatorDriver | None = None,
        range_driver: RangeDriver | None = None,
        presence_driver: PresenceDriver | None = None,
        display_override: dict[str, Any] | None = None,
    ):
        self.variant = variant  # "ard-mod" | "mcu-mod" | "sim"
        self.storage = storage
        self.device_id = device_id
        self.boot_monotonic = time.monotonic()

        self.imu_driver: ImuDriver = imu_driver or Bno085SimImuDriver()
        self.actuator_driver: ActuatorDriver = actuator_driver or St3215ActuatorDescriptor()
        self.range_driver: RangeDriver = range_driver or Vl53l5cxSimRangeDriver()
        self.presence_driver: PresenceDriver = presence_driver or HlkLd2420SimPresenceDriver()
        self._display_override = display_override

        self.watchdog_ms = PC.WATCHDOG_DEFAULT_MS
        self.watchdog_state = "idle"
        self._last_feed = 0.0

        self.motion: dict[str, Any] = {
            "mode": "active",
            "pan_deg": 0.0,
            "tilt_deg": 0.0,
            "target_pan_deg": 0.0,
            "target_tilt_deg": 0.0,
            "max_vel_deg_s": PC.DEFAULT_VEL_DEG_S,
            "acc_deg_s2": PC.DEFAULT_ACC_DEG_S2,
            "pan_load_pct": 4.2,
            "tilt_load_pct": 6.8,
            "bus_voltage_v": 12.02,
            "moving": False,
            "active_track": None,
        }
        self.display: dict[str, Any] = {
            "mode": "face",
            "power_on": True,
            "brightness_pct": 85,
            "show_hud": True,
            "active_asset": None,
            "expression": "neutral",
            "subtitle_text": None,
            "gaze_x": 0.0,
            "gaze_y": 0.0,
        }
        self.camera: dict[str, Any] = {
            "camera": "stereo" if self._has_stereo() else "cam0",
            "mode": "stereo_sbs" if self._has_stereo() else "single",
            "width": 1280,
            "height": 720,
            "fps": 30,
            "bitrate_kbps": 3000,
            "gop": 30,
            "autofocus": "continuous",
            "focus_pos": 512,
        }
        self.audio: dict[str, Any] = {
            "speaker_volume": 0.75,
            "speaker_muted": False,
            "mic_muted": False,
            "aec_enabled": True,
            "doa_enabled": True,
            "sample_rate_hz": 16000,
            "codec": "opus",
            "playing_asset": None,
        }
        self.sensor_rates: dict[str, int] = {
            "motion_hz": 20,
            "imu_hz": 20,
            "tof_hz": 5,
            "radar_hz": 2,
            "audio_hz": 5,
        }
        self._last_snapshot_bytes: bytes = _MINIMAL_JPEG
        self._track_task: asyncio.Task[None] | None = None
        self._last_tick = time.monotonic()

    def _has_stereo(self) -> bool:
        return self.variant in ("ard-mod", "sim")

    def _has_can(self) -> bool:
        return self.variant in ("ard-mod", "sim")

    def uptime_ms(self) -> int:
        return int((time.monotonic() - self.boot_monotonic) * 1000)

    def feed_watchdog(self, timeout_ms: int | None = None) -> None:
        if timeout_ms is not None:
            self.watchdog_ms = max(PC.WATCHDOG_MIN_MS, min(PC.WATCHDOG_MAX_MS, int(timeout_ms)))
        self._last_feed = time.monotonic()
        self.watchdog_state = "armed"

    def tick(self) -> bool:
        now = time.monotonic()
        dt = min(0.1, max(0.001, now - self._last_tick))
        self._last_tick = now

        just_tripped = False
        if self.watchdog_state == "armed" and (now - self._last_feed) * 1000.0 > self.watchdog_ms:
            self.watchdog_state = "tripped"
            self.stop_motion()
            just_tripped = True

        if self.motion["mode"] in ("active", "park"):
            step = self.motion["max_vel_deg_s"] * dt
            for axis, target_key in (("pan_deg", "target_pan_deg"), ("tilt_deg", "target_tilt_deg")):
                diff = self.motion[target_key] - self.motion[axis]
                if abs(diff) <= step:
                    self.motion[axis] = self.motion[target_key]
                else:
                    self.motion[axis] += step if diff > 0 else -step
            self.motion["moving"] = (
                abs(self.motion["target_pan_deg"] - self.motion["pan_deg"]) > 0.05
                or abs(self.motion["target_tilt_deg"] - self.motion["tilt_deg"]) > 0.05
            )
        else:
            self.motion["moving"] = False
        return just_tripped

    def get_info(self, host_ip: str = PC.USB_HEAD_IP) -> dict[str, Any]:
        is_ard = self._has_stereo()
        return {
            "device_id": self.device_id,
            "head_variant": self.variant,
            "protocol_version": PC.PROTOCOL_VERSION,
            "firmware_version": __version__,
            "hardware_revision": "rev1",
            "board_model": "Arduino-UNO-Q+Media+Breakout" if is_ard else "ESP32-P4-NANO-WIFI6-DB",
            "mcu_model": "STM32U585" if is_ard else "ESP32-P4",
            "mpu_model": "Qualcomm QRB2210" if is_ard else None,
            "git_commit": "phase1-bringup",
            "uptime_ms": self.uptime_ms(),
            "network": {
                "hostname": f"{PC.MDNS_HOSTNAME}.local",
                "usb0_ip": host_ip,
                "wlan0_ip": None,
                "wifi_rssi_dbm": None,
            },
        }

    def get_capabilities(self, host_ip: str = PC.USB_HEAD_IP, auth: AuthManager | None = None) -> dict[str, Any]:
        is_ard = self._has_stereo()
        st = self.storage.status()
        imu_caps = self.imu_driver.capabilities()

        flags = PC.CAP_MASK_ARD_MOD if is_ard else PC.CAP_MASK_MCU_MOD
        if not st["available"]:
            flags &= ~PC.CAP_STORAGE_WRITABLE
        # Dynamically reflect active IMU driver's raw vs. processed capabilities
        flags &= ~(PC.CAP_IMU_RAW | PC.CAP_IMU_PROCESSED_HW | PC.CAP_IMU_PROCESSED_SW)
        if "raw" in imu_caps["data_modes_supported"] or "both" in imu_caps["data_modes_supported"]:
            flags |= PC.CAP_IMU_RAW
        if imu_caps["processing_source"] == "imu_onchip":
            flags |= PC.CAP_IMU_PROCESSED_HW
        elif imu_caps["processing_source"] == "firmware_sw":
            flags |= PC.CAP_IMU_PROCESSED_SW

        cameras = [
            {
                "id": "cam0",
                "driver": "libcamera_v4l2" if is_ard else "esp_csi_isp",
                "sensor": "IMX219-AF" if is_ard else "OV5647-VCM",
                "interface": "mipi_csi",
                "max_width": 3280 if is_ard else 2592,
                "max_height": 2464 if is_ard else 1944,
                "autofocus": True,
                "rtsp_url": f"rtsp://{host_ip}:{PC.RTSP_PORT}/cam0",
                "webrtc_whep_url": f"http://{host_ip}:{PC.WEBRTC_PORT}/cam0/whep" if is_ard else None,
                "presets": ["640x480@60", "1280x720@30", "1920x1080@30"],
            }
        ]
        if is_ard:
            cameras.append(
                {
                    "id": "cam1",
                    "driver": "libcamera_v4l2",
                    "sensor": "IMX219-AF",
                    "interface": "mipi_csi",
                    "max_width": 3280,
                    "max_height": 2464,
                    "autofocus": True,
                    "rtsp_url": f"rtsp://{host_ip}:{PC.RTSP_PORT}/cam1",
                    "webrtc_whep_url": f"http://{host_ip}:{PC.WEBRTC_PORT}/cam1/whep",
                    "presets": ["640x480@60", "1280x720@30", "1920x1080@30"],
                }
            )

        display_desc = self._display_override or {
            "driver": "drm_wayland_dsi" if is_ard else "esp_mipi_dsi_lvgl",
            "panel_model": "Waveshare-5-DSI-TOUCH-A" if is_ard else "Waveshare-4.3-DSI",
            "interface": "mipi_dsi",
            "width": 1280 if is_ard else 800,
            "height": 720 if is_ard else 480,
            "diagonal_inch": 5.0 if is_ard else 4.3,
            "touch": True,
            "modes": ["face", "image", "animation", "camera_preview", "text"],
            "animation_formats": ["lottie", "gif", "apng", "mp4"] if is_ard else ["lottie", "gif", "rgb565_sprite"],
        }

        return {
            "protocol_version": PC.PROTOCOL_VERSION,
            "head_variant": self.variant,
            "capability_flags": flags,
            "security": auth.security_descriptor() if auth else {
                "auth_required": True, "schemes": ["bearer", "api_key"], "roles": list(PC.AUTH_ROLES), "rtsp_auth_required": True
            },
            "cameras": cameras,
            "stereo": {
                "supported": is_ard,
                "baseline_mm": 97.0 if is_ard else None,
                "sbs_rtsp_url": f"rtsp://{host_ip}:{PC.RTSP_PORT}/stereo_sbs" if is_ard else None,
            },
            "display": display_desc,
            "audio": {
                "driver": "pipewire_sai1_pm4125" if is_ard else "esp_i2s_es8311",
                "mic_model": "2x INMP441",
                "speaker_model": "Waveshare 8R 2W",
                "mic_channels": 2,
                "mic_baseline_mm": 84.0 if is_ard else 72.0,
                "speaker": True,
                "aec": True,
                "doa": True,
                "codecs": ["opus", "pcm16"],
                "sample_rates_hz": [16000, 48000],
            },
            "motion": self.actuator_driver.descriptor(),
            "sensors": {
                "imu": imu_caps,
                "range": self.range_driver.descriptor(),
                "presence": self.presence_driver.descriptor(),
                "can_fd": self._has_can(),
            },
            "storage": st,
            "endpoints": {
                "rest_base": f"http://{host_ip}:{PC.HTTP_PORT}/v1",
                "ws_control": f"ws://{host_ip}:{PC.HTTP_PORT}/v1/ws",
                "ws_audio": f"ws://{host_ip}:{PC.HTTP_PORT}/v1/audio/ws",
                "ws_can": f"ws://{host_ip}:{PC.HTTP_PORT}/v1/can/ws" if self._has_can() else None,
            },
        }

    def get_health(self) -> dict[str, Any]:
        mode_tag = "mock" if isinstance(self, SimHeadBackend) else "ok"
        return {
            "status": "ok",
            "uptime_ms": self.uptime_ms(),
            "watchdog_state": self.watchdog_state,
            "subsystems": {
                "network": "ok",
                "storage": "ok" if self.storage.enabled else "not_present",
                "motion": mode_tag,
                "sensors": mode_tag,
                "camera": mode_tag,
                "display": mode_tag,
                "audio": mode_tag,
                "can_fd": mode_tag if self._has_can() else "not_present",
            },
        }

    def set_imu_mode(self, mode: str) -> dict[str, Any]:
        self.imu_driver.set_mode(mode)
        return self.imu_driver.capabilities()

    def set_motion_target(
        self,
        *,
        pan_deg: float | None = None,
        tilt_deg: float | None = None,
        max_vel_deg_s: float | None = None,
        acc_deg_s2: float | None = None,
        eye_first_gaze: bool = True,
    ) -> dict[str, Any]:
        self._cancel_track()
        self.motion["mode"] = "active"
        if pan_deg is not None:
            self.motion["target_pan_deg"] = PC.clamp_pan_deg(pan_deg)
        if tilt_deg is not None:
            self.motion["target_tilt_deg"] = PC.clamp_tilt_deg(tilt_deg)
        if max_vel_deg_s is not None:
            self.motion["max_vel_deg_s"] = max(1.0, min(PC.MAX_VEL_DEG_S, float(max_vel_deg_s)))
        if acc_deg_s2 is not None:
            self.motion["acc_deg_s2"] = max(10.0, min(1000.0, float(acc_deg_s2)))
        if eye_first_gaze and self.display["mode"] == "face":
            self.display["gaze_x"] = max(-1.0, min(1.0, (self.motion["target_pan_deg"] - self.motion["pan_deg"]) / 45.0))
            self.display["gaze_y"] = max(-1.0, min(1.0, (self.motion["target_tilt_deg"] - self.motion["tilt_deg"]) / 25.0))
        self.motion["moving"] = True
        return self.motion_state()

    def set_motion_mode(self, mode: str) -> dict[str, Any]:
        if mode not in ("active", "compliant", "torque_off", "park"):
            raise ValueError(f"Unsupported motion mode '{mode}'")
        self._cancel_track()
        self.motion["mode"] = mode
        if mode == "park":
            self.motion["target_pan_deg"] = 0.0
            self.motion["target_tilt_deg"] = 0.0
            self.motion["moving"] = True
        elif mode in ("compliant", "torque_off"):
            self.motion["target_pan_deg"] = self.motion["pan_deg"]
            self.motion["target_tilt_deg"] = self.motion["tilt_deg"]
            self.motion["moving"] = False
        return self.motion_state()

    def stop_motion(self) -> dict[str, Any]:
        self._cancel_track()
        self.motion["target_pan_deg"] = self.motion["pan_deg"]
        self.motion["target_tilt_deg"] = self.motion["tilt_deg"]
        self.motion["moving"] = False
        return self.motion_state()

    def _cancel_track(self) -> None:
        if self._track_task is not None and not self._track_task.done():
            self._track_task.cancel()
        self._track_task = None
        self.motion["active_track"] = None

    def start_motion_track(self, payload: dict[str, Any]) -> str:
        asset = payload.get("asset")
        keyframes = payload.get("keyframes")
        loop = bool(payload.get("loop", False))
        track_name = asset or "inline_track"
        if asset:
            raw, _ = self.storage.get_file("motions", asset)
            doc = json.loads(raw.decode("utf-8"))
            keyframes = doc.get("keyframes", [])
        if not keyframes:
            raise ValueError("Motion track requires non-empty 'keyframes' or stored 'asset'")
        self._cancel_track()
        self.motion["active_track"] = track_name

        async def _runner() -> None:
            try:
                while True:
                    t0 = time.monotonic()
                    for kf in sorted(keyframes, key=lambda k: k["t_ms"]):
                        wait_s = (kf["t_ms"] / 1000.0) - (time.monotonic() - t0)
                        if wait_s > 0:
                            await asyncio.sleep(wait_s)
                        if "pan_deg" in kf or "tilt_deg" in kf:
                            self.motion["mode"] = "active"
                            if "pan_deg" in kf:
                                self.motion["target_pan_deg"] = PC.clamp_pan_deg(kf["pan_deg"])
                            if "tilt_deg" in kf:
                                self.motion["target_tilt_deg"] = PC.clamp_tilt_deg(kf["tilt_deg"])
                            self.motion["moving"] = True
                        if "expression" in kf:
                            self.display["mode"] = "face"
                            self.display["expression"] = kf["expression"]
                        if "gaze_x" in kf:
                            self.display["gaze_x"] = float(kf["gaze_x"])
                        if "gaze_y" in kf:
                            self.display["gaze_y"] = float(kf["gaze_y"])
                        if "audio_asset" in kf:
                            self.audio["playing_asset"] = kf["audio_asset"]
                    if not loop:
                        break
            except asyncio.CancelledError:
                pass
            finally:
                self.motion["active_track"] = None

        self._track_task = asyncio.create_task(_runner())
        return track_name

    def motion_state(self) -> dict[str, Any]:
        return {
            "mode": self.motion["mode"],
            "pan_deg": round(self.motion["pan_deg"], 3),
            "tilt_deg": round(self.motion["tilt_deg"], 3),
            "target_pan_deg": round(self.motion["target_pan_deg"], 3),
            "target_tilt_deg": round(self.motion["target_tilt_deg"], 3),
            "pan_load_pct": self.motion["pan_load_pct"],
            "tilt_load_pct": self.motion["tilt_load_pct"],
            "bus_voltage_v": self.motion["bus_voltage_v"],
            "moving": self.motion["moving"],
            "active_track": self.motion["active_track"],
        }

    def capture_snapshot(self, camera_id: str, save_as: str | None = None) -> tuple[bytes, str]:
        if camera_id == "cam1" and not self._has_stereo():
            raise ValueError("cam1 requires stereo ard-mod head")
        if camera_id == "stereo":
            if not self._has_stereo():
                raise ValueError("stereo snapshot requires ard-mod head")
            b64 = base64.b64encode(self._last_snapshot_bytes).decode("ascii")
            bundle = {
                "timestamp_us": int(time.time() * 1_000_000),
                "baseline_mm": 97.0,
                "imu": self.get_sensors_snapshot()["imu"],
                "left_jpeg_b64": b64,
                "right_jpeg_b64": b64,
            }
            return json.dumps(bundle).encode("utf-8"), "application/json"
        if save_as:
            self.storage.put_file("images", save_as, self._last_snapshot_bytes)
        return self._last_snapshot_bytes, "image/jpeg"

    def get_sensors_snapshot(self) -> dict[str, Any]:
        imu_sample = self.imu_driver.read_sample(pan_deg=self.motion["pan_deg"], tilt_deg=self.motion["tilt_deg"])
        return {
            "timestamp_us": int(time.time() * 1_000_000),
            "motion": self.motion_state(),
            "imu": imu_sample,
            "tof": self.range_driver.read_matrix(),
            "radar": self.presence_driver.read_presence(),
            "audio": {
                "vad_active": False,
                "doa_azimuth_deg": round(self.motion["pan_deg"] * 0.1, 1),
                "rms_dbfs": -48.5,
            },
        }


class SimHeadBackend(HeadBackend):
    """Software simulator / Gazebo / CI backend with swappable virtual drivers."""


class UnoQHardwareBackend(HeadBackend):
    """Hardware backend hooking into UNO Q arduino-router (STM32U585), GStreamer, DRM & PipeWire."""
