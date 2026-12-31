#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Example 04 (ROS 2 Independent): Upload & play audio, images, animations & motion choreography."""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cotbot_host import AudioStreamIO, CotBotHead


def main() -> None:
    url = os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080")
    token = os.environ.get("COTBOT_API_TOKEN", "cotbot-dev-admin-token-0001")

    with CotBotHead(url, token=token) as head:
        # 1. Generate a chime WAV & verify CBA1 binary chunking
        wav_bytes = AudioStreamIO.generate_test_tone_wav(freq_hz=523.25, duration_s=0.4)
        cba1_chunks = list(AudioStreamIO.iter_wav_cba1_frames(wav_bytes, frame_ms=20))
        print(f"Generated WAV ({len(wav_bytes)} bytes) -> {len(cba1_chunks)} x 20ms CBA1 audio frames")

        # 2. Upload chime & choreography track to head storage
        head.upload_file("audio", "greet.wav", wav_bytes)
        nod_track = {
            "name": "greeting_nod",
            "keyframes": [
                {"t_ms": 0,   "pan_deg": 0.0, "tilt_deg": 0.0,   "expression": "happy", "audio_asset": "greet.wav"},
                {"t_ms": 220, "pan_deg": 0.0, "tilt_deg": -12.0, "gaze_y": -0.3},
                {"t_ms": 480, "pan_deg": 0.0, "tilt_deg": 4.0,   "gaze_y": 0.1},
                {"t_ms": 720, "pan_deg": 0.0, "tilt_deg": 0.0,   "expression": "neutral"},
            ],
        }
        head.upload_file("motions", "greeting_nod.json", json.dumps(nod_track).encode("utf-8"))

        # 3. Play synchronized choreography on-head
        head.play_motion(asset="greeting_nod.json")
        time.sleep(0.9)
        head.show_camera("cam0", mirror=True)
        print("Media & choreography playback complete.")


if __name__ == "__main__":
    main()
