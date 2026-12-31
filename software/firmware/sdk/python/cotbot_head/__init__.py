"""CotBot Head Host Python SDK (REST + WebSocket + OpenCV helpers)."""

from .client import CotBotHeadClient
from .ws_client import CotBotHeadWSClient

__all__ = ["CotBotHeadClient", "CotBotHeadWSClient"]
