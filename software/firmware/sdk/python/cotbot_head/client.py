# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Zero-dependency HTTP/REST client for CotBot Head Protocol v1."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class CotBotAPIError(RuntimeError):
    def __init__(self, status: int, body: Any):
        super().__init__(f"HTTP {status}: {body}")
        self.status = status
        self.body = body


class CotBotHeadClient:
    def __init__(
        self,
        base_url: str = "http://10.42.0.2:8080",
        *,
        token: str | None = None,
        auth_scheme: str = "bearer",
        timeout_s: float = 5.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.token = token if token is not None else os.environ.get("COTBOT_API_TOKEN")
        self.auth_scheme = auth_scheme  # "bearer" | "api_key"
        self.timeout_s = timeout_s
        self._caps_cache: dict[str, Any] | None = None

    def _req(
        self,
        method: str,
        path: str,
        *,
        json_body: Any | None = None,
        raw_body: bytes | None = None,
        content_type: str | None = None,
    ) -> tuple[bytes, str]:
        url = f"{self.base_url}{path}"
        headers: dict[str, str] = {}
        if self.token:
            if self.auth_scheme == "api_key":
                headers["X-API-Key"] = self.token
            else:
                headers["Authorization"] = f"Bearer {self.token}"
        data: bytes | None = None
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif raw_body is not None:
            data = raw_body
            headers["Content-Type"] = content_type or "application/octet-stream"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                return resp.read(), resp.headers.get("Content-Type", "application/octet-stream")
        except urllib.error.HTTPError as exc:
            err_raw = exc.read()
            try:
                parsed = json.loads(err_raw.decode("utf-8"))
            except Exception:
                parsed = err_raw.decode("utf-8", errors="replace")
            raise CotBotAPIError(exc.code, parsed) from exc

    def _req_json(self, method: str, path: str, json_body: Any | None = None) -> Any:
        raw, _ = self._req(method, path, json_body=json_body)
        return json.loads(raw.decode("utf-8"))

    # --- Auth, Discovery & System ---
    def whoami(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/auth/whoami")

    def rotate_token(self, new_token: str, *, role: str = "admin") -> dict[str, Any]:
        resp = self._req_json("POST", "/v1/auth/rotate", {"role": role, "new_token": new_token})
        if role == "admin":
            self.token = new_token
        return resp

    def info(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/info")

    def capabilities(self, refresh: bool = False) -> dict[str, Any]:
        if self._caps_cache is None or refresh:
            self._caps_cache = self._req_json("GET", "/v1/capabilities")
        return self._caps_cache

    def has_capability(self, flag: int) -> bool:
        return bool(int(self.capabilities()["capability_flags"]) & flag)

    def imu_capabilities(self, refresh: bool = False) -> dict[str, Any]:
        return self.capabilities(refresh=refresh)["sensors"]["imu"]

    def imu_provides_processed(self) -> bool:
        return self.imu_capabilities()["processing_source"] != "none"

    def health(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/health")

    # --- Storage CRUD ---
    def storage_status(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/storage")

    def list_assets(self, namespace: str) -> list[dict[str, Any]]:
        return self._req_json("GET", f"/v1/storage/{namespace}")["files"]

    def upload_asset(self, namespace: str, name: str, data: bytes) -> dict[str, Any]:
        raw, _ = self._req("PUT", f"/v1/storage/{namespace}/{name}", raw_body=data)
        return json.loads(raw.decode("utf-8"))

    def download_asset(self, namespace: str, name: str) -> bytes:
        raw, _ = self._req("GET", f"/v1/storage/{namespace}/{name}")
        return raw

    def delete_asset(self, namespace: str, name: str) -> dict[str, Any]:
        return self._req_json("DELETE", f"/v1/storage/{namespace}/{name}")

    # --- Camera & OpenCV ---
    def get_camera_config(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/camera/config")

    def set_camera_config(self, **kwargs: Any) -> dict[str, Any]:
        return self._req_json("POST", "/v1/camera/config", kwargs)

    def capture_snapshot(
        self,
        camera_id: str = "cam0",
        *,
        width: int | None = None,
        height: int | None = None,
        quality: int = 90,
        af_trigger: bool = False,
        save_as: str | None = None,
    ) -> bytes | dict[str, Any]:
        q: dict[str, Any] = {"quality": quality, "af_trigger": str(af_trigger).lower()}
        if width is not None:
            q["width"] = width
        if height is not None:
            q["height"] = height
        if save_as is not None:
            q["save_as"] = save_as
        qs = urllib.parse.urlencode(q)
        raw, ctype = self._req("GET", f"/v1/camera/{camera_id}/snapshot?{qs}")
        if "application/json" in ctype:
            return json.loads(raw.decode("utf-8"))
        return raw

    def force_keyframe(self, camera_id: str = "cam0") -> dict[str, Any]:
        return self._req_json("POST", f"/v1/camera/{camera_id}/keyframe")

    def open_opencv_stream(self, camera_id: str = "cam0") -> Any:
        """Open the head's H.264 RTSP stream directly in OpenCV (requires opencv-python)."""
        import cv2  # type: ignore

        caps = self.capabilities()
        if camera_id == "stereo_sbs":
            url = caps["stereo"]["sbs_rtsp_url"]
        else:
            url = next(c["rtsp_url"] for c in caps["cameras"] if c["id"] == camera_id)
        cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap

    # --- Audio ---
    def get_audio_config(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/audio/config")

    def set_audio_config(self, **kwargs: Any) -> dict[str, Any]:
        return self._req_json("POST", "/v1/audio/config", kwargs)

    def play_audio(self, asset: str, *, volume: float | None = None, loop: bool = False) -> dict[str, Any]:
        body: dict[str, Any] = {"asset": asset, "loop": loop}
        if volume is not None:
            body["volume"] = volume
        return self._req_json("POST", "/v1/audio/play", body)

    def stop_audio(self) -> dict[str, Any]:
        return self._req_json("POST", "/v1/audio/stop")

    # --- Display ---
    def display_state(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/display/state")

    def display_face(self, expression: str, *, gaze_x: float = 0.0, gaze_y: float = 0.0) -> dict[str, Any]:
        return self._req_json("POST", "/v1/display/face", {"expression": expression, "gaze_x": gaze_x, "gaze_y": gaze_y})

    def display_image(self, *, asset: str | None = None, data_b64: str | None = None, fit: str = "contain") -> dict[str, Any]:
        body: dict[str, Any] = {"fit": fit}
        if asset:
            body["asset"] = asset
        if data_b64:
            body["data_b64"] = data_b64
        return self._req_json("POST", "/v1/display/image", body)

    def display_animation(self, asset: str, *, loop: bool = True, fps: float = 30.0) -> dict[str, Any]:
        return self._req_json("POST", "/v1/display/animation", {"asset": asset, "loop": loop, "fps": fps})

    def display_camera(self, source: str = "cam0", *, mirror: bool = True, tof_overlay: bool = False) -> dict[str, Any]:
        return self._req_json(
            "POST", "/v1/display/camera", {"source": source, "mirror": mirror, "tof_overlay": tof_overlay}
        )

    def display_text(self, body: str, *, title: str | None = None, layer: str = "base", ttl_ms: int = 0) -> dict[str, Any]:
        payload: dict[str, Any] = {"body": body, "layer": layer, "ttl_ms": ttl_ms}
        if title is not None:
            payload["title"] = title
        return self._req_json("POST", "/v1/display/text", payload)

    def display_hud(
        self, *, show_hud: bool | None = None, brightness_pct: int | None = None, power_on: bool | None = None
    ) -> dict[str, Any]:
        body: dict[str, Any] = {}
        if show_hud is not None:
            body["show_hud"] = show_hud
        if brightness_pct is not None:
            body["brightness_pct"] = brightness_pct
        if power_on is not None:
            body["power_on"] = power_on
        return self._req_json("POST", "/v1/display/hud", body)

    # --- Motion ---
    def set_motion_target(
        self,
        *,
        pan_deg: float | None = None,
        tilt_deg: float | None = None,
        max_vel_deg_s: float | None = None,
        acc_deg_s2: float | None = None,
        eye_first_gaze: bool = True,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {"eye_first_gaze": eye_first_gaze}
        if pan_deg is not None:
            body["pan_deg"] = pan_deg
        if tilt_deg is not None:
            body["tilt_deg"] = tilt_deg
        if max_vel_deg_s is not None:
            body["max_vel_deg_s"] = max_vel_deg_s
        if acc_deg_s2 is not None:
            body["acc_deg_s2"] = acc_deg_s2
        return self._req_json("POST", "/v1/motion/target", body)

    def set_motion_mode(self, mode: str) -> dict[str, Any]:
        return self._req_json("POST", "/v1/motion/mode", {"mode": mode})

    def play_motion(self, *, asset: str | None = None, keyframes: list[dict[str, Any]] | None = None, loop: bool = False) -> dict[str, Any]:
        body: dict[str, Any] = {"loop": loop}
        if asset:
            body["asset"] = asset
        if keyframes is not None:
            body["keyframes"] = keyframes
        return self._req_json("POST", "/v1/motion/play", body)

    def stop_motion(self) -> dict[str, Any]:
        return self._req_json("POST", "/v1/motion/stop")

    # --- Sensors (including abstract IMU mode selection) & CAN-FD ---
    def sensors_snapshot(self) -> dict[str, Any]:
        return self._req_json("GET", "/v1/sensors/snapshot")

    def set_sensors_config(
        self,
        *,
        imu_mode: str | None = None,
        imu_hz: int | None = None,
        tof_hz: int | None = None,
        radar_hz: int | None = None,
        motion_hz: int | None = None,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {}
        if imu_mode is not None:
            body["imu_mode"] = imu_mode
        if imu_hz is not None:
            body["imu_hz"] = imu_hz
        if tof_hz is not None:
            body["tof_hz"] = tof_hz
        if radar_hz is not None:
            body["radar_hz"] = radar_hz
        if motion_hz is not None:
            body["motion_hz"] = motion_hz
        resp = self._req_json("POST", "/v1/sensors/config", body)
        self._caps_cache = None
        return resp

    def send_can(self, arb_id: int, data_hex: str, *, fd: bool = True, brs: bool = True) -> dict[str, Any]:
        return self._req_json("POST", "/v1/can/send", {"arb_id": arb_id, "data_hex": data_hex, "fd": fd, "brs": brs})
