# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Cross-platform firmware packaging & OTA update helpers for CotBot `mcu-mod` & `ard-mod`."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .session import CotBotHead


def verify_firmware_bundle(artifact_path: str | Path, expected_sha256: str | None = None) -> dict[str, Any]:
    """Validate firmware artifact exists and compute/verify its SHA-256 digest."""
    p = Path(artifact_path)
    if not p.is_file():
        raise FileNotFoundError(f"Firmware artifact not found: {p}")
    raw = p.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected_sha256 and digest.lower() != expected_sha256.lower():
        raise ValueError(f"SHA-256 mismatch: expected {expected_sha256}, got {digest}")
    return {"path": str(p), "name": p.name, "size_bytes": len(raw), "sha256": digest}


def plan_firmware_update(
    head: CotBotHead,
    artifact_path: str | Path,
    *,
    expected_sha256: str | None = None,
    serial_port: str = "/dev/ttyACM0",
    ssh_user: str = "arduino",
    ssh_host: str = "10.42.0.2",
) -> dict[str, Any]:
    """Inspect connected head variant and build a verified update plan & command sequence."""
    meta = verify_firmware_bundle(artifact_path, expected_sha256=expected_sha256)
    variant = head.state.head_variant
    if variant == "unknown":
        head.connect(start_telemetry=False)
        variant = head.state.head_variant

    if variant == "mcu-mod":
        cmd = [
            "esptool.py", "--chip", "esp32p4", "--port", serial_port, "--baud", "460800",
            "write_flash", "0x20000", meta["path"],
        ]
        method = "esp32p4_usb_serial_h5"
    else:
        cmd = [
            "scp", meta["path"], f"{ssh_user}@{ssh_host}:/tmp/{meta['name']}",
        ]
        method = "unoq_ssh_deploy"

    return {
        "head_variant": variant,
        "method": method,
        "artifact": meta,
        "command": cmd,
        "tool_available": shutil.which(cmd[0]) is not None,
    }


def apply_firmware_update(plan: dict[str, Any], *, head: CotBotHead | None = None, dry_run: bool = True) -> dict[str, Any]:
    """Safely park the head and execute (or dry-run) a verified firmware update plan."""
    if head is not None:
        head.park()
    if dry_run:
        return {"ok": True, "dry_run": True, "command": plan["command"], "method": plan["method"]}
    if not plan["tool_available"]:
        raise RuntimeError(f"Required flashing tool '{plan['command'][0]}' is not installed in PATH")
    res = subprocess.run(plan["command"], check=True, capture_output=True, text=True)
    return {"ok": True, "dry_run": False, "stdout": res.stdout, "stderr": res.stderr}
