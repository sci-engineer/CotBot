#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Automated Phase 1 verification suite for CotBot Head Firmware, Security, HAL/IMU & SDK."""

from __future__ import annotations

import asyncio
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

import jsonschema
import yaml

FW_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FW_DIR / "protocol"))
sys.path.insert(0, str(FW_DIR / "ard-unoq" / "linux-qrb2210"))
sys.path.insert(0, str(FW_DIR / "sdk" / "python"))
sys.path.insert(0, str(FW_DIR / "sdk" / "mcp"))

import protocol_constants as PC  # noqa: E402
from cotbot_ard_head.auth import AuthManager  # noqa: E402
from cotbot_ard_head.backends import SimHeadBackend  # noqa: E402
from cotbot_ard_head.drivers import (  # noqa: E402
    Bno085SimImuDriver,
    RawMemsSimImuDriver,
    St3215ActuatorDescriptor,
    SwFusedSimImuDriver,
)
from cotbot_ard_head.server import CotBotHeadServer  # noqa: E402
from cotbot_ard_head.storage import AssetStorage  # noqa: E402
from cotbot_head import CotBotHeadClient, CotBotHeadWSClient  # noqa: E402
from cotbot_head.client import CotBotAPIError  # noqa: E402
from cotbot_mcp_tools import MCP_TOOLS, dispatch_mcp_tool  # noqa: E402

ADMIN_TOKEN = "cotbot-test-admin-token-0001"
OPER_TOKEN = "cotbot-test-oper-token-0002"
VIEW_TOKEN = "cotbot-test-view-token-0003"


class TestProtocolAndCComponents(unittest.TestCase):
    def test_openapi_yaml_valid_with_security_and_imu_schemas(self) -> None:
        doc = yaml.safe_load((FW_DIR / "protocol" / "openapi.yaml").read_text(encoding="utf-8"))
        self.assertEqual(doc["openapi"], "3.1.0")
        self.assertIn("BearerAuth", doc["components"]["securitySchemes"])
        self.assertIn("ApiKeyAuth", doc["components"]["securitySchemes"])
        self.assertIn("ImuCapabilities", doc["components"]["schemas"])
        self.assertIn("ImuSample", doc["components"]["schemas"])
        for required_path in (
            "/v1/auth/whoami",
            "/v1/auth/rotate",
            "/v1/info",
            "/v1/capabilities",
            "/v1/health",
            "/v1/storage",
            "/v1/storage/{namespace}/{name}",
            "/v1/camera/config",
            "/v1/camera/{camera_id}/snapshot",
            "/v1/audio/play",
            "/v1/display/face",
            "/v1/motion/target",
            "/v1/sensors/snapshot",
            "/v1/sensors/config",
            "/v1/can/send",
        ):
            self.assertIn(required_path, doc["paths"])

    def test_ws_schema_valid_and_c_py_parity(self) -> None:
        schema = json.loads((FW_DIR / "protocol" / "ws_messages.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        hdr = (FW_DIR / "protocol" / "protocol_constants.h").read_text(encoding="utf-8")
        self.assertIn("COTBOT_CAP_AUTH_REQUIRED", hdr)
        self.assertIn("COTBOT_CAP_IMU_RAW", hdr)
        self.assertIn("COTBOT_CAP_IMU_PROCESSED_HW", hdr)
        self.assertIn("COTBOT_CAP_IMU_PROCESSED_SW", hdr)

    def test_compile_and_run_c_cpp_components(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cotbot_c_test_") as td:
            td_path = Path(td)
            inc_proto = str(FW_DIR / "protocol")
            inc_stm = str(FW_DIR / "ard-unoq/stm32-rt")

            out_o = td_path / "rt_controller.o"
            subprocess.run(
                [
                    "g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-c",
                    str(FW_DIR / "ard-unoq/stm32-rt/rt_controller.cpp"),
                    "-I", inc_proto, "-I", inc_stm,
                    "-o", str(out_o),
                ],
                check=True,
            )

            exe = td_path / "test_c_components"
            subprocess.run(
                [
                    "g++", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                    str(FW_DIR / "tests/test_c_components.cpp"), str(out_o),
                    "-I", inc_proto, "-I", inc_stm,
                    "-lm", "-o", str(exe),
                ],
                check=True,
            )
            res = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
            self.assertIn("C/C++ unit tests PASSED", res.stdout)


class _BackgroundHeadServer:
    def __init__(
        self,
        variant: str = "ard-mod",
        *,
        with_storage: bool = True,
        imu_driver=None,
        actuator_driver=None,
        display_override=None,
    ):
        self.variant = variant
        self.with_storage = with_storage
        self.imu_driver = imu_driver
        self.actuator_driver = actuator_driver
        self.display_override = display_override
        self.tmp_dir = Path(tempfile.mkdtemp(prefix=f"cotbot_srv_{variant}_"))
        self.loop = asyncio.new_event_loop()
        self.port = 0
        self.ready = threading.Event()
        self.server: CotBotHeadServer | None = None
        self.thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        asyncio.set_event_loop(self.loop)
        storage = AssetStorage(
            self.tmp_dir / "storage" if self.with_storage else None,
            enabled=self.with_storage,
            backend_name="sim-fs",
        )
        auth = AuthManager(admin_token=ADMIN_TOKEN, operator_token=OPER_TOKEN, viewer_token=VIEW_TOKEN)
        backend = SimHeadBackend(
            self.variant,
            storage,
            imu_driver=self.imu_driver,
            actuator_driver=self.actuator_driver,
            display_override=self.display_override,
        )
        self.server = CotBotHeadServer(backend, auth=auth, host="127.0.0.1", port=0)
        _, self.port = self.loop.run_until_complete(self.server.start())
        self.ready.set()
        self.loop.run_forever()

    def start(self) -> str:
        self.thread.start()
        assert self.ready.wait(timeout=5.0)
        return f"http://127.0.0.1:{self.port}"

    def stop(self) -> None:
        if self.server is not None:
            fut = asyncio.run_coroutine_threadsafe(self.server.stop(), self.loop)
            fut.result(timeout=5.0)
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join(timeout=5.0)
        self.loop.close()
        shutil.rmtree(self.tmp_dir, ignore_errors=True)


class TestSecurityAuthHalAndImu(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ws_schema = json.loads((FW_DIR / "protocol" / "ws_messages.schema.json").read_text(encoding="utf-8"))
        cls.ws_validator = jsonschema.Draft202012Validator(cls.ws_schema)

    def test_authentication_rbac_and_token_rotation(self) -> None:
        srv = _BackgroundHeadServer("ard-mod", with_storage=True)
        base_url = srv.start()
        ws_url = base_url.replace("http://", "ws://") + "/v1/ws"
        try:
            # 1. Unauthenticated & wrong-token requests must be rejected with 401
            unauth = CotBotHeadClient(base_url, token="")
            for fn in (unauth.info, unauth.capabilities, unauth.health, unauth.sensors_snapshot):
                with self.assertRaises(CotBotAPIError) as err:
                    fn()
                self.assertEqual(err.exception.status, 401)

            wrong = CotBotHeadClient(base_url, token="wrong-secret-token-123456")
            with self.assertRaises(CotBotAPIError) as err:
                wrong.info()
            self.assertEqual(err.exception.status, 401)

            # Unauthenticated WS upgrade must be rejected before 101
            async def _unauth_ws() -> None:
                ws = CotBotHeadWSClient(ws_url, token="")
                with self.assertRaises(ConnectionError) as ws_err:
                    await ws.connect()
                self.assertIn("401", str(ws_err.exception))

            asyncio.run(_unauth_ws())

            # 2. Viewer token: read-only allowed, mutating endpoints return 403 Forbidden
            viewer = CotBotHeadClient(base_url, token=VIEW_TOKEN, auth_scheme="api_key")
            self.assertEqual(viewer.whoami()["role"], "viewer")
            self.assertEqual(viewer.info()["head_variant"], "ard-mod")
            self.assertIsInstance(viewer.capture_snapshot("cam0"), bytes)
            with self.assertRaises(CotBotAPIError) as err:
                viewer.set_motion_target(pan_deg=10.0)
            self.assertEqual(err.exception.status, 403)
            with self.assertRaises(CotBotAPIError) as err:
                viewer.capture_snapshot("cam0", save_as="forbidden.jpg")
            self.assertEqual(err.exception.status, 403)

            # Viewer over WebSocket (query token for browsers) can subscribe telemetry but cannot move servos
            async def _viewer_ws() -> None:
                ws = CotBotHeadWSClient(ws_url, token=VIEW_TOKEN, auth_in_query=True)
                await ws.connect()
                await ws.send("hello", {"client_name": "browser-viewer", "protocol_version": PC.PROTOCOL_VERSION})
                w = await ws.recv()
                self.ws_validator.validate(w)
                self.assertEqual(w["payload"]["role"], "viewer")
                await ws.send("motion.target", {"pan_deg": 15.0})
                err_msg = await ws.recv()
                self.ws_validator.validate(err_msg)
                self.assertEqual(err_msg["type"], "error")
                self.assertEqual(err_msg["payload"]["code"], "FORBIDDEN")
                await ws.close()

            asyncio.run(_viewer_ws())

            # 3. Operator token: control allowed, admin rotation forbidden (403)
            oper = CotBotHeadClient(base_url, token=OPER_TOKEN)
            self.assertEqual(oper.whoami()["role"], "operator")
            self.assertEqual(oper.set_motion_target(pan_deg=20.0)["target_pan_deg"], 20.0)
            with self.assertRaises(CotBotAPIError) as err:
                oper.rotate_token("new-rotated-admin-token-1234", role="admin")
            self.assertEqual(err.exception.status, 403)

            # 4. Admin token rotates admin secret -> old token rejected 401, new token works 200
            admin = CotBotHeadClient(base_url, token=ADMIN_TOKEN)
            self.assertTrue(admin.rotate_token("cotbot-new-rotated-admin-9999", role="admin")["ok"])
            self.assertEqual(admin.whoami()["role"], "admin")
            stale_admin = CotBotHeadClient(base_url, token=ADMIN_TOKEN)
            with self.assertRaises(CotBotAPIError) as err:
                stale_admin.info()
            self.assertEqual(err.exception.status, 401)
        finally:
            srv.stop()

    def test_abstract_imu_onchip_vs_raw_only_vs_software_fused(self) -> None:
        # Case A: Hardware-fused IMU (BNO085) supporting raw, processed, and both
        srv_bno = _BackgroundHeadServer("ard-mod", imu_driver=Bno085SimImuDriver())
        url_bno = srv_bno.start()
        try:
            client = CotBotHeadClient(url_bno, token=ADMIN_TOKEN)
            imu_c = client.imu_capabilities()
            self.assertEqual(imu_c["processing_source"], "imu_onchip")
            self.assertEqual(set(imu_c["data_modes_supported"]), {"raw", "processed", "both"})
            self.assertTrue(client.has_capability(PC.CAP_IMU_RAW))
            self.assertTrue(client.has_capability(PC.CAP_IMU_PROCESSED_HW))
            self.assertFalse(client.has_capability(PC.CAP_IMU_PROCESSED_SW))

            s_both = client.sensors_snapshot()["imu"]
            self.assertTrue(s_both["has_raw"] and s_both["has_processed"])
            self.assertIsNotNone(s_both["raw"])
            self.assertIsNotNone(s_both["processed"])

            client.set_sensors_config(imu_mode="raw")
            s_raw = client.sensors_snapshot()["imu"]
            self.assertTrue(s_raw["has_raw"] and not s_raw["has_processed"])
            self.assertIsNone(s_raw["processed"])

            client.set_sensors_config(imu_mode="processed")
            s_proc = client.sensors_snapshot()["imu"]
            self.assertTrue(not s_proc["has_raw"] and s_proc["has_processed"])
            self.assertIsNone(s_proc["raw"])
        finally:
            srv_bno.stop()

        # Case B: Swapped raw-only 6-DOF IMU (ICM-42688-P) + swapped Dynamixel actuator & 4.5" DSI LCD
        custom_display = {
            "driver": "custom_dsi_4_5",
            "panel_model": "Generic-4.5-DSI",
            "interface": "mipi_dsi",
            "width": 854,
            "height": 480,
            "diagonal_inch": 4.5,
            "touch": True,
            "modes": ["face", "image", "animation", "camera_preview", "text"],
            "animation_formats": ["lottie", "gif"],
        }
        srv_raw = _BackgroundHeadServer(
            "ard-mod",
            imu_driver=RawMemsSimImuDriver(model="ICM-42688-P"),
            actuator_driver=St3215ActuatorDescriptor(driver="dynamixel_ttl", model="Dynamixel XL430-W250"),
            display_override=custom_display,
        )
        url_raw = srv_raw.start()
        try:
            client = CotBotHeadClient(url_raw, token=ADMIN_TOKEN)
            caps = client.capabilities()
            self.assertEqual(caps["motion"]["model"], "Dynamixel XL430-W250")
            self.assertEqual(caps["display"]["diagonal_inch"], 4.5)
            imu_c = client.imu_capabilities()
            self.assertEqual(imu_c["model"], "ICM-42688-P")
            self.assertEqual(imu_c["processing_source"], "none")
            self.assertEqual(imu_c["data_modes_supported"], ["raw"])
            self.assertFalse(client.imu_provides_processed())
            self.assertTrue(client.has_capability(PC.CAP_IMU_RAW))
            self.assertFalse(client.has_capability(PC.CAP_IMU_PROCESSED_HW))
            self.assertFalse(client.has_capability(PC.CAP_IMU_PROCESSED_SW))

            snap = client.sensors_snapshot()["imu"]
            self.assertTrue(snap["has_raw"] and not snap["has_processed"])
            self.assertIsNone(snap["processed"])
            self.assertIsNone(snap["raw"]["mag_ut"])

            with self.assertRaises(CotBotAPIError) as err:
                client.set_sensors_config(imu_mode="processed")
            self.assertEqual(err.exception.status, 400)
            self.assertEqual(err.exception.body["code"], "IMU_MODE_UNSUPPORTED")
        finally:
            srv_raw.stop()

        # Case C: Raw IMU paired with on-head software fusion (`processing_source == "firmware_sw"`)
        srv_sw = _BackgroundHeadServer("ard-mod", imu_driver=SwFusedSimImuDriver(model="MPU6050"))
        url_sw = srv_sw.start()
        try:
            client = CotBotHeadClient(url_sw, token=ADMIN_TOKEN)
            imu_c = client.imu_capabilities()
            self.assertEqual(imu_c["model"], "MPU6050")
            self.assertEqual(imu_c["processing_source"], "firmware_sw")
            self.assertTrue(client.has_capability(PC.CAP_IMU_PROCESSED_SW))
            self.assertFalse(client.has_capability(PC.CAP_IMU_PROCESSED_HW))
            snap = client.sensors_snapshot()["imu"]
            self.assertEqual(snap["processing_source"], "firmware_sw")
            self.assertTrue(snap["has_raw"] and snap["has_processed"])
        finally:
            srv_sw.stop()

    def test_full_end_to_end_authenticated_workflow_and_ws(self) -> None:
        srv = _BackgroundHeadServer("ard-mod", with_storage=True)
        base_url = srv.start()
        try:
            client = CotBotHeadClient(base_url, token=ADMIN_TOKEN)
            client.upload_asset("images", "logo.png", b"\x89PNG\r\n\x1a\ncotbot")
            client.upload_asset("audio", "chime.wav", b"RIFF0000WAVE")
            client.upload_asset("animations", "sparkle.json", b'{"v":"5.7.4"}')
            client.upload_asset("motions", "nod.json", json.dumps({
                "keyframes": [{"t_ms": 0, "pan_deg": 12.0, "tilt_deg": -8.0, "expression": "happy"}]
            }).encode("utf-8"))

            self.assertEqual(client.display_image(asset="logo.png")["mode"], "image")
            self.assertEqual(client.display_animation("sparkle.json")["mode"], "animation")
            self.assertEqual(client.display_camera("stereo_sbs")["mode"], "camera_preview")
            self.assertEqual(client.display_text("Hi!", title="CotBot")["mode"], "text")
            self.assertTrue(client.play_audio("chime.wav")["ok"])
            self.assertTrue(client.play_motion(asset="nod.json")["ok"])
            self.assertGreaterEqual(len(MCP_TOOLS), 7)
            self.assertEqual(dispatch_mcp_tool(client, "cotbot_capture_image", {"camera_id": "cam0"})["mime_type"], "image/jpeg")

            ws_url = base_url.replace("http://", "ws://") + "/v1/ws"

            async def _run_ws() -> None:
                ws = CotBotHeadWSClient(ws_url, token=OPER_TOKEN)
                await ws.connect()
                await ws.send("hello", {"client_name": "oper-client", "protocol_version": PC.PROTOCOL_VERSION, "watchdog_ms": 200})
                welcome = await ws.recv()
                self.ws_validator.validate(welcome)
                self.assertEqual(welcome["payload"]["role"], "operator")

                await ws.send("sensors.subscribe", {"motion_hz": 25, "imu_hz": 25, "imu_mode": "both"})
                seen: set[str] = set()
                deadline = time.monotonic() + 1.0
                while time.monotonic() < deadline and not ({"telemetry.motion", "telemetry.imu", "event.watchdog"} <= seen):
                    msg = await ws.recv(timeout_s=1.0)
                    self.ws_validator.validate(msg)
                    if msg["type"] == "telemetry.imu":
                        self.assertEqual(msg["payload"]["processing_source"], "imu_onchip")
                        self.assertTrue(msg["payload"]["has_raw"] and msg["payload"]["has_processed"])
                    seen.add(msg["type"])
                self.assertIn("telemetry.imu", seen)
                self.assertIn("event.watchdog", seen)
                await ws.close()

            asyncio.run(_run_ws())
        finally:
            srv.stop()

    def test_no_storage_graceful_degradation(self) -> None:
        srv = _BackgroundHeadServer("ard-mod", with_storage=False)
        base_url = srv.start()
        try:
            client = CotBotHeadClient(base_url, token=ADMIN_TOKEN)
            self.assertFalse(client.storage_status()["available"])
            with self.assertRaises(CotBotAPIError) as err:
                client.list_assets("images")
            self.assertEqual(err.exception.status, 503)
        finally:
            srv.stop()


if __name__ == "__main__":
    unittest.main(verbosity=2)
