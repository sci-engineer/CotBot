#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Automated end-to-end test suite for CotBot Host Software (Library, Video, Audio, Web, CLI, GUI & Examples)."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from pathlib import Path

HOST_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = HOST_DIR.parent
sys.path.insert(0, str(HOST_DIR))
sys.path.insert(0, str(REPO_ROOT / "firmware" / "protocol"))
sys.path.insert(0, str(REPO_ROOT / "firmware" / "sdk" / "python"))
sys.path.insert(0, str(REPO_ROOT / "firmware" / "ard-unoq" / "linux-qrb2210"))

from cotbot_ard_head.auth import AuthManager  # noqa: E402
from cotbot_ard_head.backends import SimHeadBackend  # noqa: E402
from cotbot_ard_head.drivers import Bno085SimImuDriver, RawMemsSimImuDriver  # noqa: E402
from cotbot_ard_head.server import CotBotHeadServer  # noqa: E402
from cotbot_ard_head.storage import AssetStorage  # noqa: E402

from cotbot_host import AudioStreamIO, CotBotHead, pack_audio_frame, unpack_audio_frame  # noqa: E402
from cotbot_host.cli import main as cli_main  # noqa: E402
from cotbot_host.gui_app import format_imu_summary, tof_mm_to_hex_color  # noqa: E402
from cotbot_host.ota import apply_firmware_update, plan_firmware_update  # noqa: E402
from cotbot_host.video import build_gstreamer_rtsp_pipeline, split_stereo_sbs  # noqa: E402
from cotbot_host.web_app import CotBotWebConsoleServer  # noqa: E402

TEST_TOKEN = "cotbot-host-suite-admin-token-01"


class _BgHead:
    def __init__(self, variant: str = "ard-mod", imu_driver=None):
        self.variant = variant
        self.imu_driver = imu_driver
        self.tmp = Path(tempfile.mkdtemp(prefix=f"cotbot_host_head_{variant}_"))
        self.loop = asyncio.new_event_loop()
        self.ready = threading.Event()
        self.port = 0
        self.server: CotBotHeadServer | None = None
        self.thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        asyncio.set_event_loop(self.loop)
        st = AssetStorage(self.tmp / "storage", enabled=True, backend_name="sim-fs")
        auth = AuthManager(admin_token=TEST_TOKEN)
        backend = SimHeadBackend(self.variant, st, imu_driver=self.imu_driver)
        self.server = CotBotHeadServer(backend, auth=auth, host="127.0.0.1", port=0)
        _, self.port = self.loop.run_until_complete(self.server.start())
        self.ready.set()
        self.loop.run_forever()

    def start(self) -> str:
        self.thread.start()
        assert self.ready.wait(5.0)
        return f"http://127.0.0.1:{self.port}"

    def stop(self) -> None:
        if self.server is not None:
            asyncio.run_coroutine_threadsafe(self.server.stop(), self.loop).result(5.0)
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(5.0)
        self.loop.close()
        shutil.rmtree(self.tmp, ignore_errors=True)


class _BgWebConsole:
    def __init__(self, head: CotBotHead):
        self.head = head
        self.loop = asyncio.new_event_loop()
        self.ready = threading.Event()
        self.port = 0
        self.web: CotBotWebConsoleServer | None = None
        self.thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        asyncio.set_event_loop(self.loop)
        self.web = CotBotWebConsoleServer(self.head, host="127.0.0.1", port=0)
        _, self.port = self.loop.run_until_complete(self.web.start())
        self.ready.set()
        self.loop.run_forever()

    def start(self) -> str:
        self.thread.start()
        assert self.ready.wait(5.0)
        return f"http://127.0.0.1:{self.port}"

    def stop(self) -> None:
        if self.web is not None:
            asyncio.run_coroutine_threadsafe(self.web.stop(), self.loop).result(5.0)
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(5.0)
        self.loop.close()


class TestHostLibraryVideoAudioGui(unittest.TestCase):
    def test_audio_cba1_and_wav_chunking(self) -> None:
        wav = AudioStreamIO.generate_test_tone_wav(freq_hz=440.0, duration_s=0.2, sample_rate_hz=16000)
        chunks = list(AudioStreamIO.iter_wav_cba1_frames(wav, frame_ms=20))
        self.assertEqual(len(chunks), 10)
        first = unpack_audio_frame(chunks[0])
        self.assertEqual(first.channels, 1)
        self.assertEqual(first.sample_rate_khz, 16)
        self.assertEqual(first.seq, 1)
        self.assertEqual(pack_audio_frame(first), chunks[0])

    def test_video_sbc_gstreamer_pipelines_and_stereo_split(self) -> None:
        self.assertIn("nvv4l2decoder", build_gstreamer_rtsp_pipeline("rtsp://10.42.0.2:8554/cam0", sbc_platform="jetson"))
        self.assertIn("v4l2h264dec", build_gstreamer_rtsp_pipeline("rtsp://10.42.0.2:8554/cam0", sbc_platform="rpi"))
        self.assertIn("avdec_h264", build_gstreamer_rtsp_pipeline("rtsp://10.42.0.2:8554/cam0", sbc_platform="linux"))

        class _FakeArray:
            def __init__(self, rows: int, cols: int):
                self.shape = (rows, cols, 3)
                self._data = [[(r, c) for c in range(cols)] for r in range(rows)]
            def __getitem__(self, item):
                _, col_slice = item
                return [row[col_slice] for row in self._data]

        left, right = split_stereo_sbs(_FakeArray(4, 10))
        self.assertEqual(len(left[0]), 5)
        self.assertEqual(len(right[0]), 5)
        self.assertEqual(left[0][0], (0, 0))
        self.assertEqual(right[0][0], (0, 5))

    def test_gui_helpers(self) -> None:
        self.assertEqual(tof_mm_to_hex_color(150), "#ff0000")
        self.assertEqual(tof_mm_to_hex_color(2500), "#0000ff")
        txt = format_imu_summary({
            "model": "ICM-42688-P", "processing_source": "none", "data_mode": "raw",
            "has_raw": True, "has_processed": False,
            "raw": {"accel_m_s2": [0.0, 0.0, 9.81], "gyro_rad_s": [0.0, 0.0, 0.0]},
        })
        self.assertIn("RAW ONLY", txt)


class TestHostEndToEnd(unittest.TestCase):
    def test_session_video_web_console_cli_ota_and_examples(self) -> None:
        bg_head = _BgHead("ard-mod", imu_driver=Bno085SimImuDriver())
        head_url = bg_head.start()
        tmp_dir = Path(tempfile.mkdtemp(prefix="cotbot_host_io_"))
        try:
            # 1. Core CotBotHead session + background WebSocket telemetry + state callbacks
            events: list[str] = []
            with CotBotHead(head_url, token=TEST_TOKEN) as head:
                head.state.subscribe(lambda topic, _val: events.append(topic))
                summary = head.summary()
                self.assertEqual(summary["head_variant"], "ard-mod")
                self.assertEqual(summary["imu_processing_source"], "imu_onchip")
                self.assertTrue(summary["stereo"])

                # Wait briefly for WS telemetry updates
                deadline = time.monotonic() + 1.5
                while time.monotonic() < deadline and "imu" not in events:
                    time.sleep(0.05)
                self.assertIn("imu", events)
                self.assertTrue(head.state.ws_connected)

                # VideoStreamReader (HTTP snapshot fallback in zero-cv2 env)
                with head.open_video_stream("cam0", prefer_rtsp=False, target_fps=10.0) as vr:
                    vf = vr.read(timeout_s=2.0)
                    self.assertIsNotNone(vf)
                    assert vf is not None and vf.jpeg_bytes is not None
                    self.assertTrue(vf.jpeg_bytes.startswith(b"\xff\xd8"))

                # File upload + display + audio
                img_file = tmp_dir / "test_img.png"
                img_file.write_bytes(b"\x89PNG\r\n\x1a\nhost-test")
                self.assertEqual(head.show_image_file(img_file)["mode"], "image")

                # 2. Browser Web Console live HTTP & MJPEG test
                bg_web = _BgWebConsole(head)
                web_url = bg_web.start()
                try:
                    with urllib.request.urlopen(f"{web_url}/", timeout=3.0) as r:
                        html = r.read().decode("utf-8")
                        self.assertIn("CotBot Head Web Console", html)
                    with urllib.request.urlopen(f"{web_url}/api/state", timeout=3.0) as r:
                        st = json.loads(r.read().decode("utf-8"))
                        self.assertEqual(st["head_variant"], "ard-mod")
                        self.assertTrue(st["connected"])
                    # MJPEG stream yields multipart JPEG frame
                    with urllib.request.urlopen(f"{web_url}/api/stream.mjpeg?cam=cam0", timeout=3.0) as r:
                        chunk = r.read(256)
                        self.assertIn(b"--frame", chunk)
                        self.assertIn(b"\xff\xd8", chunk)

                    def _post_web(path: str, obj: dict) -> dict:
                        req = urllib.request.Request(
                            f"{web_url}{path}",
                            data=json.dumps(obj).encode("utf-8"),
                            headers={"Content-Type": "application/json"},
                            method="POST",
                        )
                        with urllib.request.urlopen(req, timeout=3.0) as resp:
                            return json.loads(resp.read().decode("utf-8"))

                    self.assertEqual(_post_web("/api/motion/target", {"pan_deg": 18.0, "tilt_deg": 6.0})["target_pan_deg"], 18.0)
                    self.assertEqual(_post_web("/api/display/face", {"expression": "curious"})["expression"], "curious")
                    self.assertEqual(_post_web("/api/display/text", {"title": "Web", "body": "Hi!"})["mode"], "text")
                    self.assertTrue(_post_web("/api/audio/chime", {})["ok"])
                    b64_img = base64.b64encode(b"\x89PNG\r\n\x1a\nweb-img").decode("ascii")
                    self.assertEqual(_post_web("/api/display/upload-image", {"name": "web.png", "data_b64": b64_img})["mode"], "image")
                    st_rep = _post_web("/api/selftest", {})
                    self.assertTrue(st_rep["ok"])
                    self.assertGreaterEqual(st_rep["passed_count"], 7)
                finally:
                    bg_web.stop()

                # 3. OTA plan & SHA-256 verification (dry-run)
                fw_bin = tmp_dir / "cotbot_head.bin"
                fw_bytes = b"COTBOT-FW-IMAGE-V0.2.0"
                fw_bin.write_bytes(fw_bytes)
                digest = hashlib.sha256(fw_bytes).hexdigest()
                plan = plan_firmware_update(head, fw_bin, expected_sha256=digest)
                self.assertEqual(plan["method"], "unoq_ssh_deploy")
                res = apply_firmware_update(plan, head=head, dry_run=True)
                self.assertTrue(res["ok"] and res["dry_run"])

            # 4. CLI test tools (`probe`, `test-all`, `bench-check`, `snapshot`, `ota-update`)
            snap_out = tmp_dir / "cli_snap.jpg"
            bench_dir = tmp_dir / "bench_snaps"
            self.assertEqual(cli_main(["--head", head_url, "--token", TEST_TOKEN, "probe"]), 0)
            self.assertEqual(cli_main(["--head", head_url, "--token", TEST_TOKEN, "test-all"]), 0)
            self.assertEqual(
                cli_main(["--head", head_url, "--token", TEST_TOKEN, "bench-check", "--non-interactive", "--save-dir", str(bench_dir)]),
                0,
            )
            self.assertTrue((bench_dir / "bench_cam0.jpg").read_bytes().startswith(b"\xff\xd8"))
            self.assertTrue((bench_dir / "bench_cam1.jpg").read_bytes().startswith(b"\xff\xd8"))
            self.assertEqual(cli_main(["--head", head_url, "--token", TEST_TOKEN, "snapshot", "-o", str(snap_out)]), 0)
            self.assertTrue(snap_out.read_bytes().startswith(b"\xff\xd8"))
            self.assertEqual(cli_main(["--head", head_url, "--token", TEST_TOKEN, "ota-update", str(fw_bin), "--sha256", digest]), 0)

            # 5. Live run pure-Python examples & syntax-check OpenCV/ROS 2 examples
            env = {**os.environ, "COTBOT_HEAD_URL": head_url, "COTBOT_API_TOKEN": TEST_TOKEN}
            for ex in ("01_quickstart_no_ros.py", "03_sensor_and_imu_fusion.py", "04_audio_and_media_playback.py"):
                subprocess.run([sys.executable, str(HOST_DIR / "examples" / ex)], env=env, check=True, capture_output=True)
            for ex in ("02_opencv_vision_tracking.py", "05_ros2_head_node.py", "06_ros2_opencv_face_follower.py"):
                py_compile.compile(str(HOST_DIR / "examples" / ex), doraise=True)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            bg_head.stop()

    def test_mcu_mod_raw_only_imu_and_ota_plan(self) -> None:
        bg_head = _BgHead("mcu-mod", imu_driver=RawMemsSimImuDriver(model="ICM-42688-P"))
        head_url = bg_head.start()
        tmp_dir = Path(tempfile.mkdtemp(prefix="cotbot_mcu_ota_"))
        try:
            with CotBotHead(head_url, token=TEST_TOKEN) as head:
                imu = head.get_imu(refresh=True)
                assert imu is not None
                self.assertTrue(imu.is_raw_only)
                self.assertTrue(imu.has_raw and not imu.has_processed)
                fw_bin = tmp_dir / "cotbot_mcu_head.bin"
                fw_bin.write_bytes(b"ESP32P4-BIN")
                plan = plan_firmware_update(head, fw_bin, serial_port="/dev/ttyACM0")
                self.assertEqual(plan["method"], "esp32p4_usb_serial_h5")
                self.assertEqual(plan["command"][0], "esptool.py")
            # Verify guided bench-check works on mcu-mod (mono cam + raw-only IMU, 8 checks)
            self.assertEqual(
                cli_main(["--head", head_url, "--token", TEST_TOKEN, "bench-check", "--non-interactive"]),
                0,
            )
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            bg_head.stop()


if __name__ == "__main__":
    unittest.main(verbosity=2)
