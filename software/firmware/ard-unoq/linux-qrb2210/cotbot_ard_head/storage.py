# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Atomic namespaced asset storage for CotBot Head (images, animations, audio, motions, calibration)."""

from __future__ import annotations

import hashlib
import mimetypes
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import protocol_constants as PC

_NAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,96}$")


class StorageError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


class AssetStorage:
    def __init__(
        self,
        root_dir: Path | None,
        *,
        enabled: bool = True,
        max_file_bytes: int = 32 * 1024 * 1024,
        backend_name: str = "emmc",
    ):
        self.root_dir = Path(root_dir) if root_dir is not None else None
        self.enabled = enabled and (self.root_dir is not None)
        self.max_file_bytes = max_file_bytes
        self.backend_name = backend_name if self.enabled else "none"
        if self.enabled and self.root_dir is not None:
            self.root_dir.mkdir(parents=True, exist_ok=True)
            for ns in PC.STORAGE_NAMESPACES:
                (self.root_dir / ns).mkdir(parents=True, exist_ok=True)

    def _check_ready(self) -> Path:
        if not self.enabled or self.root_dir is None:
            raise StorageError(503, "STORAGE_UNAVAILABLE", "No writable storage backend is mounted")
        return self.root_dir

    def _resolve(self, namespace: str, name: str | None = None) -> Path:
        root = self._check_ready()
        if namespace not in PC.STORAGE_NAMESPACES:
            raise StorageError(400, "INVALID_NAMESPACE", f"Unsupported namespace '{namespace}'")
        ns_dir = (root / namespace).resolve()
        if name is None:
            return ns_dir
        if not _NAME_RE.match(name) or name.startswith(".") or ".." in name:
            raise StorageError(400, "INVALID_NAME", f"Invalid asset name '{name}'")
        target = (ns_dir / name).resolve()
        if target.parent != ns_dir:
            raise StorageError(400, "PATH_TRAVERSAL", "Path traversal rejected")
        return target

    def status(self) -> dict[str, Any]:
        if not self.enabled or self.root_dir is None:
            return {
                "available": False,
                "backend": "none",
                "total_bytes": 0,
                "free_bytes": 0,
                "max_file_bytes": 0,
                "namespaces": list(PC.STORAGE_NAMESPACES),
            }
        usage = shutil.disk_usage(self.root_dir)
        return {
            "available": True,
            "backend": self.backend_name,
            "total_bytes": int(usage.total),
            "free_bytes": int(usage.free),
            "max_file_bytes": int(self.max_file_bytes),
            "namespaces": list(PC.STORAGE_NAMESPACES),
        }

    def list_files(self, namespace: str) -> list[dict[str, Any]]:
        ns_dir = self._resolve(namespace)
        out: list[dict[str, Any]] = []
        for entry in sorted(ns_dir.iterdir()):
            if not entry.is_file() or not _NAME_RE.match(entry.name):
                continue
            out.append(self._describe(namespace, entry))
        return out

    def put_file(self, namespace: str, name: str, data: bytes) -> dict[str, Any]:
        target = self._resolve(namespace, name)
        if len(data) > self.max_file_bytes:
            raise StorageError(413, "FILE_TOO_LARGE", f"Exceeds max_file_bytes ({self.max_file_bytes})")
        tmp = target.with_name(f".{target.name}.tmp")
        tmp.write_bytes(data)
        tmp.replace(target)
        return self._describe(namespace, target, data=data)

    def get_file(self, namespace: str, name: str) -> tuple[bytes, str]:
        target = self._resolve(namespace, name)
        if not target.is_file():
            raise StorageError(404, "NOT_FOUND", f"Asset '{namespace}/{name}' not found")
        mime, _ = mimetypes.guess_type(target.name)
        return target.read_bytes(), mime or "application/octet-stream"

    def delete_file(self, namespace: str, name: str) -> None:
        target = self._resolve(namespace, name)
        if not target.is_file():
            raise StorageError(404, "NOT_FOUND", f"Asset '{namespace}/{name}' not found")
        target.unlink()

    def exists(self, namespace: str, name: str) -> bool:
        try:
            return self._resolve(namespace, name).is_file()
        except StorageError:
            return False

    @staticmethod
    def _describe(namespace: str, path: Path, data: bytes | None = None) -> dict[str, Any]:
        raw = data if data is not None else path.read_bytes()
        st = path.stat()
        mime, _ = mimetypes.guess_type(path.name)
        return {
            "namespace": namespace,
            "name": path.name,
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "mime_type": mime or "application/octet-stream",
            "updated_at": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
        }
