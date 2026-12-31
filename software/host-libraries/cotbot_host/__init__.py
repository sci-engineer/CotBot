# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""CotBot Cross-Platform Host Software Library (ROS 2 Independent)."""

from __future__ import annotations

import sys
from pathlib import Path

# Auto-add repo-local firmware/sdk/python & firmware/protocol when running from a source checkout
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _extra in (_REPO_ROOT / "firmware" / "sdk" / "python", _REPO_ROOT / "firmware" / "protocol"):
    if _extra.is_dir() and str(_extra) not in sys.path:
        sys.path.insert(0, str(_extra))

from .audio import AudioFrame, AudioStreamIO, pack_audio_frame, unpack_audio_frame
from .session import CotBotHead
from .state import HeadState, ImuReading
from .video import VideoFrame, VideoStreamReader

__version__ = "0.1.0"

__all__ = [
    "AudioFrame",
    "AudioStreamIO",
    "CotBotHead",
    "HeadState",
    "ImuReading",
    "VideoFrame",
    "VideoStreamReader",
    "pack_audio_frame",
    "unpack_audio_frame",
]
