# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""High-performance threaded video frame reader for SBCs (Jetson / RPi 5 / VENTUNO Q) & desktops.

Features:
- Zero-backlog `latest-frame` background capture thread so OpenCV/ML loops never suffer RTSP lag.
- Auto-selects hardware-accelerated GStreamer decode pipelines on Jetson (`nvv4l2decoder`) and
  ARM SBCs (`v4l2h264dec`), falling back to FFmpeg OpenCV RTSP or authenticated HTTP JPEG snapshots.
- Built-in stereo side-by-side (`stereo_sbs`) splitter returning `(left, right)` views cleanly.
"""

from __future__ import annotations

import platform
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cotbot_head.client import CotBotHeadClient


@dataclass(frozen=True)
class VideoFrame:
    camera_id: str
    timestamp_s: float
    seq: int
    source: str                # "rtsp_hw" | "rtsp_ffmpeg" | "http_snapshot"
    jpeg_bytes: bytes | None   # Raw JPEG (always available in http_snapshot or encoded on demand)
    image: Any | None = None   # OpenCV BGR numpy.ndarray when cv2 is installed


def detect_sbc_platform() -> str:
    """Detect SBC family for optimal hardware H.264 decode pipeline selection."""
    if platform.system() != "Linux":
        return platform.system().lower()
    model_path = Path("/proc/device-tree/model")
    if model_path.is_file():
        txt = model_path.read_text(errors="ignore").lower()
        if "jetson" in txt or "orin" in txt or "tegra" in txt:
            return "jetson"
        if "raspberry pi" in txt:
            return "rpi"
        if "qualcomm" in txt or "ventuno" in txt or "qrb" in txt:
            return "qualcomm_sbc"
    return "linux"


def build_gstreamer_rtsp_pipeline(rtsp_url: str, *, sbc_platform: str | None = None, latency_ms: int = 40) -> str:
    """Return an SBC-optimized low-latency GStreamer H.264 RTSP pipeline string for OpenCV."""
    plat = sbc_platform or detect_sbc_platform()
    if plat == "jetson":
        decoder = "nvv4l2decoder enable-max-performance=1 ! nvvidconv ! video/x-raw,format=BGRx ! videoconvert"
    elif plat in ("rpi", "qualcomm_sbc"):
        decoder = "v4l2h264dec ! videoconvert"
    else:
        decoder = "avdec_h264 ! videoconvert"
    return (
        f"rtspsrc location={rtsp_url} latency={latency_ms} drop-on-latency=true ! "
        f"rtph264depay ! h264parse ! {decoder} ! "
        "video/x-raw,format=BGR ! appsink drop=true max-buffers=1 sync=false"
    )


def split_stereo_sbs(frame_array: Any) -> tuple[Any, Any]:
    """Split a side-by-side stereo numpy/OpenCV frame into (left, right) zero-copy slices."""
    h, w = frame_array.shape[:2]
    half = w // 2
    return frame_array[:, :half], frame_array[:, half : half * 2]


class VideoStreamReader:
    """Threaded latest-frame reader with automatic RTSP -> HTTP snapshot fallback."""

    def __init__(
        self,
        client: CotBotHeadClient,
        *,
        camera_id: str = "cam0",
        rtsp_url: str | None = None,
        prefer_rtsp: bool = True,
        snapshot_fps: float = 15.0,
    ):
        self.client = client
        self.camera_id = camera_id
        self.rtsp_url = rtsp_url
        self.prefer_rtsp = prefer_rtsp
        self.snapshot_fps = max(1.0, float(snapshot_fps))

        self._lock = threading.Lock()
        self._cond = threading.Condition(self._lock)
        self._latest: VideoFrame | None = None
        self._seq = 0
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> "VideoStreamReader":
        if self._thread is not None and self._thread.is_alive():
            return self
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name=f"cotbot-video-{self.camera_id}", daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None

    def __enter__(self) -> "VideoStreamReader":
        return self.start()

    def __exit__(self, *_exc: Any) -> None:
        self.stop()

    def read(self, timeout_s: float = 2.0) -> VideoFrame | None:
        """Return the newest frame (waits up to timeout_s if no frame has arrived yet)."""
        with self._cond:
            if self._latest is None:
                self._cond.wait(timeout=timeout_s)
            return self._latest

    def _publish(self, source: str, jpeg_bytes: bytes | None, image: Any | None) -> None:
        with self._cond:
            self._seq += 1
            self._latest = VideoFrame(
                camera_id=self.camera_id,
                timestamp_s=time.monotonic(),
                seq=self._seq,
                source=source,
                jpeg_bytes=jpeg_bytes,
                image=image,
            )
            self._cond.notify_all()

    def _try_open_cv2_rtsp(self) -> tuple[Any, str] | None:
        if not self.prefer_rtsp or not self.rtsp_url:
            return None
        try:
            import cv2  # type: ignore
        except ImportError:
            return None

        # Try SBC hardware GStreamer pipeline first if OpenCV was built with GStreamer
        if hasattr(cv2, "CAP_GSTREAMER"):
            gst = build_gstreamer_rtsp_pipeline(self.rtsp_url)
            cap = cv2.VideoCapture(gst, cv2.CAP_GSTREAMER)
            if cap.isOpened():
                return cap, "rtsp_hw"
            cap.release()

        cap = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if cap.isOpened():
            return cap, "rtsp_ffmpeg"
        cap.release()
        return None

    def _loop(self) -> None:
        rtsp = self._try_open_cv2_rtsp()
        if rtsp is not None:
            cap, src_tag = rtsp
            try:
                import cv2  # type: ignore
                while not self._stop.is_set():
                    ok, img = cap.read()
                    if not ok or img is None:
                        time.sleep(0.02)
                        continue
                    self._publish(src_tag, None, img)
            finally:
                cap.release()
            return

        # Authenticated HTTP JPEG snapshot fallback (works everywhere, incl. --sim & zero-cv2 SBCs)
        cv2_mod = None
        np_mod = None
        try:
            import cv2 as _cv2  # type: ignore
            import numpy as _np  # type: ignore
            cv2_mod, np_mod = _cv2, _np
        except ImportError:
            pass

        period = 1.0 / self.snapshot_fps
        snap_cam = "cam0" if self.camera_id == "stereo_sbs" else self.camera_id
        while not self._stop.is_set():
            t0 = time.monotonic()
            try:
                raw = self.client.capture_snapshot(snap_cam)
                if isinstance(raw, bytes):
                    img = None
                    if cv2_mod is not None and np_mod is not None:
                        arr = np_mod.frombuffer(raw, dtype=np_mod.uint8)
                        img = cv2_mod.imdecode(arr, cv2_mod.IMREAD_COLOR)
                    self._publish("http_snapshot", raw, img)
            except Exception:
                time.sleep(0.25)
                continue
            rem = period - (time.monotonic() - t0)
            if rem > 0:
                self._stop.wait(timeout=rem)
