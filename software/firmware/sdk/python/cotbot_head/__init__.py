# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""CotBot Head Host Python SDK (REST + WebSocket + OpenCV helpers)."""

from .client import CotBotHeadClient
from .ws_client import CotBotHeadWSClient

__all__ = ["CotBotHeadClient", "CotBotHeadWSClient"]
