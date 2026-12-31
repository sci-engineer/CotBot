# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Authenticated unified /v1 HTTP/REST + WebSocket (/v1/ws) asyncio server for CotBot Head."""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any
from urllib.parse import parse_qs, urlsplit

import protocol_constants as PC
from .auth import AuthError, AuthManager
from .backends import HeadBackend
from .storage import StorageError
from .ws_proto import build_accept_key, ws_recv_frame, ws_send_close, ws_send_pong, ws_send_text

_STATUS_TEXT = {
    200: "OK",
    201: "Created",
    202: "Accepted",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    413: "Payload Too Large",
    501: "Not Implemented",
    503: "Service Unavailable",
}


class CotBotHeadServer:
    def __init__(
        self,
        backend: HeadBackend,
        *,
        auth: AuthManager | None = None,
        host: str = "0.0.0.0",
        port: int = PC.HTTP_PORT,
    ):
        self.backend = backend
        self.auth = auth or AuthManager()
        self.host = host
        self.port = port
        self._server: asyncio.AbstractServer | None = None
        self._tick_task: asyncio.Task[None] | None = None
        self._ws_clients: set[asyncio.StreamWriter] = set()

    async def start(self) -> tuple[str, int]:
        self._server = await asyncio.start_server(self._handle_conn, self.host, self.port)
        self._tick_task = asyncio.create_task(self._tick_loop())
        sock = self._server.sockets[0].getsockname()
        return str(sock[0]), int(sock[1])

    async def stop(self) -> None:
        if self._tick_task is not None:
            self._tick_task.cancel()
            try:
                await self._tick_task
            except asyncio.CancelledError:
                pass
        for w in list(self._ws_clients):
            try:
                await ws_send_close(w)
                w.close()
            except Exception:
                pass
        self._ws_clients.clear()
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()

    async def _tick_loop(self) -> None:
        while True:
            tripped = self.backend.tick()
            if tripped:
                evt = {
                    "type": "event.watchdog",
                    "ts_ms": self.backend.uptime_ms(),
                    "payload": {"state": "tripped", "action": "motion_hold"},
                }
                await self._broadcast_ws(evt)
            await asyncio.sleep(0.02)

    async def _broadcast_ws(self, msg: dict[str, Any]) -> None:
        raw = json.dumps(msg)
        dead = []
        for w in list(self._ws_clients):
            try:
                await ws_send_text(w, raw)
            except Exception:
                dead.append(w)
        for w in dead:
            self._ws_clients.discard(w)

    async def _handle_conn(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            req_line = await reader.readline()
            if not req_line:
                return
            parts = req_line.decode("latin-1").strip().split(" ")
            if len(parts) < 2:
                return
            method, raw_target = parts[0].upper(), parts[1]

            headers: dict[str, str] = {}
            while True:
                line = await reader.readline()
                if not line or line in (b"\r\n", b"\n"):
                    break
                if b":" in line:
                    k, v = line.decode("latin-1").split(":", 1)
                    headers[k.strip().lower()] = v.strip()

            parsed = urlsplit(raw_target)
            path = parsed.path
            query = {k: v[-1] for k, v in parse_qs(parsed.query).items()}

            if path == "/v1/ws" and headers.get("upgrade", "").lower() == "websocket":
                await self._handle_ws(reader, writer, headers, query)
                return

            content_len = int(headers.get("content-length", "0"))
            body = await reader.readexactly(content_len) if content_len > 0 else b""
            status, ctype, resp_bytes, extra_hdrs = await self._dispatch_http(method, path, query, body, headers)
            await self._write_http(writer, status, ctype, resp_bytes, extra_hdrs)
        except (asyncio.IncompleteReadError, ConnectionError):
            pass
        finally:
            self._ws_clients.discard(writer)
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    @staticmethod
    async def _write_http(
        writer: asyncio.StreamWriter,
        status: int,
        content_type: str,
        payload: bytes,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        reason = _STATUS_TEXT.get(status, "OK")
        lines = [
            f"HTTP/1.1 {status} {reason}",
            f"Content-Type: {content_type}",
            f"Content-Length: {len(payload)}",
            "Connection: close",
        ]
        if extra_headers:
            for k, v in extra_headers.items():
                lines.append(f"{k}: {v}")
        head = ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")
        writer.write(head + payload)
        await writer.drain()

    @staticmethod
    def _json_resp(status: int, obj: Any, extra_headers: dict[str, str] | None = None) -> tuple[int, str, bytes, dict[str, str]]:
        return status, "application/json", json.dumps(obj).encode("utf-8"), extra_headers or {}

    @staticmethod
    def _err(status: int, code: str, message: str) -> tuple[int, str, bytes, dict[str, str]]:
        hdrs = {"WWW-Authenticate": 'Bearer realm="cotbot-head"'} if status == 401 else {}
        return CotBotHeadServer._json_resp(status, {"ok": False, "code": code, "message": message}, hdrs)

    def _advertised_ip(self, headers: dict[str, str]) -> str:
        host_hdr = headers.get("host", "")
        return host_hdr.split(":")[0] if host_hdr else PC.USB_HEAD_IP

    @staticmethod
    def _required_role(method: str, path: str) -> str:
        if path in ("/v1/auth/rotate", "/v1/system/reboot"):
            return "admin"
        if method == "GET":
            return "viewer"
        return "operator"

    async def _dispatch_http(
        self, method: str, path: str, query: dict[str, str], body: bytes, headers: dict[str, str]
    ) -> tuple[int, str, bytes, dict[str, str]]:
        b = self.backend
        ip = self._advertised_ip(headers)
        try:
            required = self._required_role(method, path)
            role, token_hint = self.auth.authenticate(headers, query=query, required_role=required)

            # --- Auth ---
            if method == "GET" and path == "/v1/auth/whoami":
                return self._json_resp(200, {"authenticated": True, "role": role, "token_hint": token_hint})
            if method == "POST" and path == "/v1/auth/rotate":
                data = json.loads(body or b"{}")
                target_role = data.get("role", "admin")
                self.auth.set_token(target_role, data["new_token"])
                return self._json_resp(200, {"ok": True, "message": f"Rotated token for role '{target_role}'"})

            # --- System & Discovery ---
            if method == "GET" and path == "/v1/info":
                return self._json_resp(200, b.get_info(ip))
            if method == "GET" and path == "/v1/capabilities":
                return self._json_resp(200, b.get_capabilities(ip, self.auth))
            if method == "GET" and path == "/v1/health":
                return self._json_resp(200, b.get_health())
            if method == "POST" and path == "/v1/system/reboot":
                data = json.loads(body or b"{}")
                if data.get("park_first", True):
                    b.set_motion_mode("park")
                return self._json_resp(202, {"ok": True, "message": f"Reboot scheduled (target={data.get('target', 'all')})"})

            # --- Storage CRUD ---
            if path == "/v1/storage" and method == "GET":
                return self._json_resp(200, b.storage.status())
            if path.startswith("/v1/storage/"):
                segs = path[len("/v1/storage/"):].split("/")
                if len(segs) == 1 and method == "GET":
                    ns = segs[0]
                    return self._json_resp(200, {"namespace": ns, "files": b.storage.list_files(ns)})
                if len(segs) == 2:
                    ns, name = segs
                    if method == "PUT":
                        info = b.storage.put_file(ns, name, body)
                        return self._json_resp(201, info)
                    if method == "GET":
                        raw, mime = b.storage.get_file(ns, name)
                        return 200, mime, raw, {}
                    if method == "DELETE":
                        b.storage.delete_file(ns, name)
                        return self._json_resp(200, {"ok": True, "message": f"Deleted {ns}/{name}"})

            # --- Camera ---
            if path == "/v1/camera/config":
                if method == "GET":
                    return self._json_resp(200, b.camera)
                if method == "POST":
                    cfg = json.loads(body or b"{}")
                    if cfg.get("mode") in ("dual_independent", "stereo_sbs") and not b._has_stereo():
                        return self._err(400, "STEREO_UNSUPPORTED", "Head does not support stereo cameras")
                    b.camera.update(cfg)
                    return self._json_resp(200, b.camera)
            if path.startswith("/v1/camera/") and path.endswith("/snapshot") and method == "GET":
                cam_id = path[len("/v1/camera/"):-len("/snapshot")]
                save_as = query.get("save_as")
                if save_as and PC.AUTH_ROLE_LEVEL[role] < PC.AUTH_ROLE_LEVEL["operator"]:
                    raise AuthError(403, "FORBIDDEN", "Saving snapshots to storage requires operator role")
                raw, ctype = b.capture_snapshot(cam_id, save_as=save_as)
                return 200, ctype, raw, {}
            if path.startswith("/v1/camera/") and path.endswith("/keyframe") and method == "POST":
                cam_id = path[len("/v1/camera/"):-len("/keyframe")]
                return self._json_resp(200, {"ok": True, "message": f"IDR keyframe requested on {cam_id}"})

            # --- Audio ---
            if path == "/v1/audio/config":
                if method == "GET":
                    return self._json_resp(200, b.audio)
                if method == "POST":
                    b.audio.update(json.loads(body or b"{}"))
                    return self._json_resp(200, b.audio)
            if path == "/v1/audio/play" and method == "POST":
                data = json.loads(body or b"{}")
                asset = data.get("asset")
                if not asset or not b.storage.exists("audio", asset):
                    return self._err(404, "ASSET_NOT_FOUND", f"Audio asset '{asset}' not found in storage/audio/")
                b.audio["playing_asset"] = asset
                if "volume" in data:
                    b.audio["speaker_volume"] = float(data["volume"])
                return self._json_resp(200, {"ok": True, "message": f"Playing {asset}"})
            if path == "/v1/audio/stop" and method == "POST":
                b.audio["playing_asset"] = None
                return self._json_resp(200, {"ok": True, "message": "Audio playback stopped"})

            # --- Display ---
            if path == "/v1/display/state" and method == "GET":
                return self._json_resp(200, b.display)
            if path == "/v1/display/face" and method == "POST":
                data = json.loads(body or b"{}")
                b.display.update({
                    "mode": "face",
                    "expression": data.get("expression", "neutral"),
                    "gaze_x": float(data.get("gaze_x", 0.0)),
                    "gaze_y": float(data.get("gaze_y", 0.0)),
                    "active_asset": None,
                })
                return self._json_resp(200, b.display)
            if path == "/v1/display/image" and method == "POST":
                data = json.loads(body or b"{}")
                asset = data.get("asset")
                if asset and not b.storage.exists("images", asset):
                    return self._err(404, "ASSET_NOT_FOUND", f"Image '{asset}' not found in storage/images/")
                b.display.update({"mode": "image", "active_asset": asset or "inline_image"})
                return self._json_resp(200, b.display)
            if path == "/v1/display/animation" and method == "POST":
                data = json.loads(body or b"{}")
                asset = data.get("asset")
                if not asset or not b.storage.exists("animations", asset):
                    return self._err(404, "ASSET_NOT_FOUND", f"Animation '{asset}' not found in storage/animations/")
                b.display.update({"mode": "animation", "active_asset": asset})
                return self._json_resp(200, b.display)
            if path == "/v1/display/camera" and method == "POST":
                data = json.loads(body or b"{}")
                b.display.update({"mode": "camera_preview", "active_asset": data.get("source", "cam0")})
                return self._json_resp(200, b.display)
            if path == "/v1/display/text" and method == "POST":
                data = json.loads(body or b"{}")
                if data.get("layer", "base") == "subtitle":
                    b.display["subtitle_text"] = data.get("body", "")
                else:
                    b.display.update({"mode": "text", "subtitle_text": data.get("body", ""), "active_asset": None})
                return self._json_resp(200, b.display)
            if path == "/v1/display/hud" and method == "POST":
                data = json.loads(body or b"{}")
                for k in ("show_hud", "brightness_pct", "power_on"):
                    if k in data:
                        b.display[k] = data[k]
                return self._json_resp(200, b.display)

            # --- Motion ---
            if path == "/v1/motion/target" and method == "POST":
                data = json.loads(body or b"{}")
                state = b.set_motion_target(
                    pan_deg=data.get("pan_deg"),
                    tilt_deg=data.get("tilt_deg"),
                    max_vel_deg_s=data.get("max_vel_deg_s"),
                    acc_deg_s2=data.get("acc_deg_s2"),
                    eye_first_gaze=data.get("eye_first_gaze", True),
                )
                return self._json_resp(200, state)
            if path == "/v1/motion/mode" and method == "POST":
                data = json.loads(body or b"{}")
                return self._json_resp(200, b.set_motion_mode(data["mode"]))
            if path == "/v1/motion/play" and method == "POST":
                data = json.loads(body or b"{}")
                name = b.start_motion_track(data)
                return self._json_resp(200, {"ok": True, "message": f"Playing motion track '{name}'"})
            if path == "/v1/motion/stop" and method == "POST":
                return self._json_resp(200, b.stop_motion())

            # --- Sensors (including abstract IMU raw/processed mode selection) ---
            if path == "/v1/sensors/snapshot" and method == "GET":
                return self._json_resp(200, b.get_sensors_snapshot())
            if path == "/v1/sensors/config" and method == "POST":
                data = json.loads(body or b"{}")
                if "imu_mode" in data:
                    b.set_imu_mode(data["imu_mode"])
                for k in ("motion_hz", "imu_hz", "tof_hz", "radar_hz"):
                    if k in data:
                        b.sensor_rates[k] = int(data[k])
                return self._json_resp(200, {"ok": True, "message": "Sensor telemetry & IMU config updated"})

            # --- CAN-FD ---
            if path == "/v1/can/send" and method == "POST":
                if not b._has_can():
                    return self._err(501, "CAN_UNSUPPORTED", "CAN-FD not supported on this head variant")
                data = json.loads(body or b"{}")
                return self._json_resp(200, {"ok": True, "message": f"Queued CAN frame 0x{int(data['arb_id']):X}"})

            return self._err(404, "NOT_FOUND", f"Unknown route {method} {path}")
        except AuthError as exc:
            return self._err(exc.status, exc.code, exc.message)
        except StorageError as exc:
            return self._err(exc.status, exc.code, exc.message)
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            code = "IMU_MODE_UNSUPPORTED" if "IMU_MODE_UNSUPPORTED" in str(exc) else "BAD_REQUEST"
            return self._err(400, code, str(exc))

    async def _handle_ws(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
        headers: dict[str, str],
        query: dict[str, str],
    ) -> None:
        # Enforce authentication BEFORE switching protocols
        try:
            ws_role, _ = self.auth.authenticate(headers, query=query, required_role="viewer")
        except AuthError as exc:
            status, ctype, raw, extra = self._err(exc.status, exc.code, exc.message)
            await self._write_http(writer, status, ctype, raw, extra)
            return

        key = headers.get("sec-websocket-key")
        if not key:
            await self._write_http(writer, 400, "text/plain", b"Missing Sec-WebSocket-Key")
            return
        accept = build_accept_key(key)
        writer.write(
            (
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
            ).encode("ascii")
        )
        await writer.drain()
        self._ws_clients.add(writer)

        sub_rates = {"motion_hz": 0, "imu_hz": 0, "tof_hz": 0, "radar_hz": 0, "audio_hz": 0}
        telem_task: asyncio.Task[None] | None = None

        async def _telem_loop() -> None:
            last_sent = {k: 0.0 for k in sub_rates}
            while True:
                now = time.monotonic()
                snap = self.backend.get_sensors_snapshot()
                mapping = (
                    ("motion_hz", "telemetry.motion", snap["motion"]),
                    ("imu_hz", "telemetry.imu", snap["imu"]),
                    ("tof_hz", "telemetry.tof", snap["tof"]),
                    ("radar_hz", "telemetry.radar", snap["radar"]),
                    ("audio_hz", "telemetry.audio", snap["audio"]),
                )
                for key_hz, msg_type, payload in mapping:
                    hz = sub_rates[key_hz]
                    if hz > 0 and (now - last_sent[key_hz]) >= (1.0 / hz):
                        last_sent[key_hz] = now
                        await ws_send_text(
                            writer,
                            json.dumps({"type": msg_type, "ts_ms": self.backend.uptime_ms(), "payload": payload}),
                        )
                await asyncio.sleep(0.01)

        try:
            telem_task = asyncio.create_task(_telem_loop())
            while True:
                frame = await ws_recv_frame(reader)
                if frame is None:
                    break
                opcode, raw = frame
                if opcode == 0x8:
                    await ws_send_close(writer)
                    break
                if opcode == 0x9:
                    await ws_send_pong(writer, raw)
                    continue
                if opcode != 0x1:
                    continue

                msg = json.loads(raw.decode("utf-8"))
                mtype = msg.get("type", "")
                seq = msg.get("seq")
                payload = msg.get("payload") or {}
                reply = await self._handle_ws_message(ws_role, mtype, seq, payload, sub_rates)
                if reply is not None:
                    await ws_send_text(writer, json.dumps(reply))
        finally:
            if telem_task is not None:
                telem_task.cancel()
                try:
                    await telem_task
                except asyncio.CancelledError:
                    pass
            self._ws_clients.discard(writer)

    async def _handle_ws_message(
        self, role: str, mtype: str, seq: int | None, payload: dict[str, Any], sub_rates: dict[str, int]
    ) -> dict[str, Any]:
        b = self.backend
        ts = b.uptime_ms()
        base: dict[str, Any] = {"ts_ms": ts}
        if seq is not None:
            base["seq"] = seq

        # Enforce operator scope for mutating WebSocket commands
        operator_cmds = {"motion.target", "motion.mode", "motion.play", "motion.stop", "display.set", "audio.play", "audio.stop", "camera.config", "can.tx"}
        if mtype in operator_cmds and PC.AUTH_ROLE_LEVEL[role] < PC.AUTH_ROLE_LEVEL["operator"]:
            return {**base, "type": "error", "payload": {"code": "FORBIDDEN", "message": f"Role '{role}' cannot invoke '{mtype}'"}}

        try:
            if mtype == "hello":
                wd = payload.get("watchdog_ms", PC.WATCHDOG_DEFAULT_MS)
                b.feed_watchdog(wd)
                caps = b.get_capabilities(auth=self.auth)
                info = b.get_info()
                return {
                    **base,
                    "type": "welcome",
                    "payload": {
                        "device_id": info["device_id"],
                        "head_variant": info["head_variant"],
                        "protocol_version": PC.PROTOCOL_VERSION,
                        "firmware_version": info["firmware_version"],
                        "capability_flags": caps["capability_flags"],
                        "role": role,
                        "watchdog_ms": b.watchdog_ms,
                    },
                }
            if mtype == "heartbeat":
                b.feed_watchdog()
                return {**base, "type": "heartbeat_ack", "payload": {}}
            if mtype == "motion.target":
                b.feed_watchdog()
                st = b.set_motion_target(
                    pan_deg=payload.get("pan_deg"),
                    tilt_deg=payload.get("tilt_deg"),
                    max_vel_deg_s=payload.get("max_vel_deg_s"),
                    acc_deg_s2=payload.get("acc_deg_s2"),
                    eye_first_gaze=payload.get("eye_first_gaze", True),
                )
                return {**base, "type": "ack", "payload": {"for_type": mtype, "motion": st}}
            if mtype == "motion.mode":
                b.feed_watchdog()
                st = b.set_motion_mode(payload["mode"])
                return {**base, "type": "ack", "payload": {"for_type": mtype, "motion": st}}
            if mtype == "motion.play":
                b.feed_watchdog()
                name = b.start_motion_track(payload)
                return {**base, "type": "ack", "payload": {"for_type": mtype, "track": name}}
            if mtype == "motion.stop":
                b.feed_watchdog()
                st = b.stop_motion()
                return {**base, "type": "ack", "payload": {"for_type": mtype, "motion": st}}
            if mtype == "display.set":
                b.feed_watchdog()
                b.display["mode"] = payload["mode"]
                for k in ("expression", "gaze_x", "gaze_y"):
                    if k in payload:
                        b.display[k] = payload[k]
                if "asset" in payload:
                    b.display["active_asset"] = payload["asset"]
                if "source" in payload:
                    b.display["active_asset"] = payload["source"]
                if "body" in payload:
                    b.display["subtitle_text"] = payload["body"]
                return {**base, "type": "ack", "payload": {"for_type": mtype, "display": b.display}}
            if mtype == "sensors.subscribe":
                if "imu_mode" in payload:
                    if PC.AUTH_ROLE_LEVEL[role] < PC.AUTH_ROLE_LEVEL["operator"]:
                        return {**base, "type": "error", "payload": {"code": "FORBIDDEN", "message": "Changing imu_mode requires operator role"}}
                    b.set_imu_mode(payload["imu_mode"])
                for k in sub_rates:
                    if k in payload:
                        sub_rates[k] = max(0, int(payload[k]))
                return {**base, "type": "ack", "payload": {"for_type": mtype, "rates": dict(sub_rates)}}
            if mtype == "can.tx":
                if not b._has_can():
                    return {**base, "type": "error", "payload": {"code": "CAN_UNSUPPORTED", "message": "No CAN-FD"}}
                return {**base, "type": "can.rx", "payload": payload}
            return {**base, "type": "error", "payload": {"code": "UNKNOWN_TYPE", "message": f"Unsupported '{mtype}'"}}
        except (KeyError, ValueError, StorageError) as exc:
            code = "IMU_MODE_UNSUPPORTED" if "IMU_MODE_UNSUPPORTED" in str(exc) else "BAD_COMMAND"
            return {**base, "type": "error", "payload": {"code": code, "message": str(exc)}}
