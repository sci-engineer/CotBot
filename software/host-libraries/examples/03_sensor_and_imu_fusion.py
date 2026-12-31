#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Example 03 (ROS 2 Independent): Handling raw-only vs. on-chip processed IMUs + 8x8 ToF."""

import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cotbot_host import CotBotHead


def estimate_pitch_from_raw_accel(accel_m_s2: list[float]) -> float:
    ax, ay, az = accel_m_s2
    return math.degrees(math.atan2(-ax, math.sqrt(ay * ay + az * az)))


def main() -> None:
    url = os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080")
    token = os.environ.get("COTBOT_API_TOKEN", "cotbot-dev-admin-token-0001")

    with CotBotHead(url, token=token) as head:
        imu_caps = head.state.imu_capabilities
        print(f"Detected IMU: {imu_caps['model']} (driver={imu_caps['driver']}, source={imu_caps['processing_source']})")

        imu = head.get_imu(refresh=True)
        assert imu is not None
        if imu.has_processed and imu.processed:
            print(f"Using fused orientation ({imu.processing_source}): quat={imu.processed['quat_xyzw']} euler={imu.processed['euler_deg']}")
        elif imu.has_raw and imu.raw:
            pitch_deg = estimate_pitch_from_raw_accel(imu.raw["accel_m_s2"])
            print(f"Raw-only IMU detected ({imu.model}) -> host computed pitch={pitch_deg:.2f} deg from raw accel={imu.raw['accel_m_s2']}")

        snap = head.refresh_sensors()
        dists = snap["tof"]["distance_mm"]
        print(f"ToF 8x8 range: min={min(dists)} mm, max={max(dists)} mm | Radar present={snap['radar']['present']}")


if __name__ == "__main__":
    main()
