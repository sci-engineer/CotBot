# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Zero-dependency asyncio RFC 6455 WebSocket client for CotBot `/v1/ws`."""

from __future__ import annotations

import asyncio
import base64
import json
import os
import struct
import time
from typing import Any
from urllib.parse import urlsplit


class CotBotHeadWSClient:
    def __init__(
        self,
        ws_url: str = "ws://10.42.0.2:8080/v1/ws",
        *,
        token: str | None = None,
        auth_in_query: bool = False,
    ):
        self.ws_url = ws_url
        self.token = token if token is not None else os.environ.get("COTBOT_API_TOKEN")
        self.auth_in_query = auth_in_query
        self._reader: asyncio.StreamReader | None = None
        self._writer: asyncio.StreamWriter | None = None
        self._seq = 0

    async def connect(self) -> None:
        parsed = urlsplit(self.ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 8080
        path = parsed.path or "/v1/ws"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        if self.token and self.auth_in_query:
            sep = "&" if "?" in path else "?"
            path = f"{path}{sep}token={self.token}"

        self._reader, self._writer = await asyncio.open_connection(host, port)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        lines = [
            f"GET {path} HTTP/1.1",
            f"Host: {host}:{port}",
            "Upgrade: websocket",
            "Connection: Upgrade",
            f"Sec-WebSocket-Key: {key}",
            "Sec-WebSocket-Version: 13",
        ]
        if self.token and not self.auth_in_query:
            lines.append(f"Authorization: Bearer {self.token}")
        req = ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")
        self._writer.write(req)
        await self._writer.drain()

        status = await self._reader.readline()
        if b"101" not in status:
            await self.close()
            raise ConnectionError(f"WebSocket handshake failed: {status.decode('latin-1', errors='replace').strip()}")
        while True:
            line = await self._reader.readline()
            if not line or line in (b"\r\n", b"\n"):
                break

    async def send(self, msg_type: str, payload: dict[str, Any] | None = None) -> int:
        assert self._writer is not None
        self._seq += 1
        envelope = {
            "type": msg_type,
            "seq": self._seq,
            "ts_ms": int(time.monotonic() * 1000),
            "payload": payload or {},
        }
        raw = json.dumps(envelope).encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])  # FIN + Text
        n = len(raw)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(raw))
        self._writer.write(bytes(header) + mask + masked)
        await self._writer.drain()
        return self._seq

    async def recv(self, timeout_s: float = 2.0) -> dict[str, Any]:
        assert self._reader is not None
        hdr = await asyncio.wait_for(self._reader.readexactly(2), timeout=timeout_s)
        length = hdr[1] & 0x7F
        if length == 126:
            length = struct.unpack("!H", await self._reader.readexactly(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", await self._reader.readexactly(8))[0]
        data = await asyncio.wait_for(self._reader.readexactly(length), timeout=timeout_s)
        return json.loads(data.decode("utf-8"))

    async def close(self) -> None:
        if self._writer is not None:
            self._writer.close()
            try:
                await self._writer.wait_closed()
            except Exception:
                pass
            self._writer = None
            self._reader = None
