#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Example 01 (ROS 2 Independent): Connect, authenticate, inspect capabilities, move & display."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cotbot_host import CotBotHead


def main() -> None:
    url = os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080")
    token = os.environ.get("COTBOT_API_TOKEN", "cotbot-dev-admin-token-0001")

    with CotBotHead(url, token=token) as head:
        print("Connected summary:", head.summary())
        head.show_face("happy", gaze_x=0.35, gaze_y=0.0)
        head.look_at(pan_deg=20.0, tilt_deg=8.0, max_vel_deg_s=100.0)
        head.show_text("Hello from pure Python (no ROS 2 needed)!", title="CotBot")

        jpg = head.capture_jpeg("cam0")
        print(f"Captured cam0 JPEG: {len(jpg)} bytes")

        imu = head.get_imu(refresh=True)
        print(f"IMU: {imu.model} | source={imu.processing_source} | raw={imu.has_raw} | processed={imu.has_processed}")
        head.park()


if __name__ == "__main__":
    main()
