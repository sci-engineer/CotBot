# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Constant-time Bearer / X-API-Key authentication & role-based access control (RBAC)."""

from __future__ import annotations

import hmac
import json
import secrets
from pathlib import Path
from typing import Any

import protocol_constants as PC

MIN_TOKEN_LEN = 16


class AuthError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


class AuthManager:
    """Manages per-role API tokens with constant-time verification and optional disk persistence."""

    def __init__(
        self,
        *,
        admin_token: str | None = None,
        operator_token: str | None = None,
        viewer_token: str | None = None,
        auth_file: Path | None = None,
    ):
        self._auth_file = auth_file
        self._tokens: dict[str, str] = {}
        if auth_file and auth_file.is_file():
            saved = json.loads(auth_file.read_text(encoding="utf-8"))
            for role in PC.AUTH_ROLES:
                if isinstance(saved.get(role), str) and len(saved[role]) >= MIN_TOKEN_LEN:
                    self._tokens[role] = saved[role]

        if admin_token:
            self.set_token("admin", admin_token, persist=False)
        if operator_token:
            self.set_token("operator", operator_token, persist=False)
        if viewer_token:
            self.set_token("viewer", viewer_token, persist=False)

        if "admin" not in self._tokens:
            self._tokens["admin"] = secrets.token_urlsafe(24)

    @property
    def admin_token(self) -> str:
        return self._tokens["admin"]

    def set_token(self, role: str, new_token: str, *, persist: bool = True) -> None:
        if role not in PC.AUTH_ROLES:
            raise ValueError(f"Invalid role '{role}'")
        if not isinstance(new_token, str) or len(new_token) < MIN_TOKEN_LEN:
            raise ValueError(f"API token must be at least {MIN_TOKEN_LEN} characters")
        self._tokens[role] = new_token
        if persist and self._auth_file is not None:
            self._auth_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._auth_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._tokens, indent=2), encoding="utf-8")
            tmp.chmod(0o600)
            tmp.replace(self._auth_file)

    def verify_raw_token(self, token: str | None) -> str | None:
        if not token:
            return None
        matched: str | None = None
        # Check every configured role in constant time so timing doesn't leak role match
        for role in ("admin", "operator", "viewer"):
            expected = self._tokens.get(role)
            if expected and hmac.compare_digest(token.encode("utf-8"), expected.encode("utf-8")):
                if matched is None:
                    matched = role
        return matched

    def extract_token(self, headers: dict[str, str], query: dict[str, str] | None = None) -> str | None:
        auth_hdr = headers.get("authorization", "")
        if auth_hdr.startswith("Bearer "):
            return auth_hdr[7:].strip()
        api_key = headers.get("x-api-key", "").strip()
        if api_key:
            return api_key
        if query and query.get("token"):
            return query["token"].strip()
        return None

    def authenticate(
        self,
        headers: dict[str, str],
        *,
        query: dict[str, str] | None = None,
        required_role: str = "viewer",
    ) -> tuple[str, str]:
        token = self.extract_token(headers, query)
        role = self.verify_raw_token(token)
        if role is None:
            raise AuthError(401, "UNAUTHORIZED", "Valid Bearer or X-API-Key token required")
        if PC.AUTH_ROLE_LEVEL[role] < PC.AUTH_ROLE_LEVEL[required_role]:
            raise AuthError(403, "FORBIDDEN", f"Role '{role}' cannot access endpoint requiring '{required_role}'")
        hint = f"{token[:4]}...{token[-4:]}" if token and len(token) >= 8 else "****"
        return role, hint

    def security_descriptor(self) -> dict[str, Any]:
        return {
            "auth_required": True,
            "schemes": ["bearer", "api_key", "ws_query_token"],
            "roles": list(PC.AUTH_ROLES),
            "rtsp_auth_required": True,
        }
