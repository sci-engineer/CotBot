# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""CLI entry point for Authenticated CotBot Head Daemon with pluggable hardware drivers."""

from __future__ import annotations

import argparse
import asyncio
import os
import signal
from pathlib import Path

import protocol_constants as PC
from .auth import AuthManager
from .backends import SimHeadBackend, UnoQHardwareBackend
from .drivers import Bno085SimImuDriver, RawMemsSimImuDriver, SwFusedSimImuDriver
from .server import CotBotHeadServer
from .storage import AssetStorage


def _build_imu_driver(name: str):
    if name == "icm42688-raw":
        return RawMemsSimImuDriver(model="ICM-42688-P")
    if name == "mpu6050-sw":
        return SwFusedSimImuDriver(model="MPU6050")
    return Bno085SimImuDriver()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="CotBot Head Authenticated Streaming & Control Daemon")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=PC.HTTP_PORT)
    parser.add_argument("--variant", choices=("ard-mod", "mcu-mod", "sim"), default="ard-mod")
    parser.add_argument("--imu-driver", choices=("bno085", "icm42688-raw", "mpu6050-sw"), default="bno085")
    parser.add_argument("--storage-dir", default="/tmp/cotbot_head_storage")
    parser.add_argument("--no-storage", action="store_true", help="Run with storage unavailable")
    parser.add_argument("--token", default=os.environ.get("COTBOT_API_TOKEN"), help="Admin Bearer token (>=16 chars)")
    parser.add_argument("--auth-file", default=os.environ.get("COTBOT_AUTH_FILE"), help="Optional auth JSON file")
    parser.add_argument("--sim", action="store_true", help="Run software simulator backend")
    args = parser.parse_args(argv)

    auth = AuthManager(
        admin_token=args.token,
        auth_file=Path(args.auth_file) if args.auth_file else None,
    )
    storage = AssetStorage(
        None if args.no_storage else Path(args.storage_dir),
        enabled=not args.no_storage,
        backend_name="sim-fs" if args.sim else "emmc",
    )
    imu_drv = _build_imu_driver(args.imu_driver)
    backend = (
        SimHeadBackend(args.variant, storage, imu_driver=imu_drv)
        if args.sim
        else UnoQHardwareBackend(args.variant, storage, imu_driver=imu_drv)
    )
    server = CotBotHeadServer(backend, auth=auth, host=args.host, port=args.port)

    async def _run() -> None:
        host, port = await server.start()
        print(
            f"CotBot Head Daemon ({args.variant}, imu={args.imu_driver}, sim={args.sim}) "
            f"listening on http://{host}:{port} [Auth: Bearer required]",
            flush=True,
        )
        if not args.token and not args.auth_file:
            print(f"Generated ephemeral admin token: {auth.admin_token}", flush=True)
        stop_evt = asyncio.Event()
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, stop_evt.set)
            except NotImplementedError:
                pass
        await stop_evt.wait()
        await server.stop()

    asyncio.run(_run())


if __name__ == "__main__":
    main()
