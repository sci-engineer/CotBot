#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Example 02 (ROS 2 Independent): SBC-optimized OpenCV vision tracking driving pan/tilt + gaze.

Uses `VideoStreamReader` (threaded latest-frame HW-decoded RTSP on Jetson / RPi 5 / VENTUNO Q
with automatic HTTP JPEG snapshot fallback) so OpenCV loops never suffer stale-frame lag.
"""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cotbot_host import CotBotHead
from cotbot_host.video import split_stereo_sbs


def main() -> None:
    import cv2  # type: ignore

    url = os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080")
    token = os.environ.get("COTBOT_API_TOKEN", "cotbot-dev-admin-token-0001")

    with CotBotHead(url, token=token) as head:
        cam_id = "stereo_sbs" if head.state.has_stereo else "cam0"
        pan_cmd, tilt_cmd = 0.0, 0.0
        print(f"Tracking on {head.state.head_variant} using stream '{cam_id}' (press 'q' to quit)...")

        with head.open_video_stream(cam_id, prefer_rtsp=True) as stream:
            while True:
                vf = stream.read(timeout_s=1.0)
                if vf is None or vf.image is None:
                    continue
                img = vf.image
                if cam_id == "stereo_sbs":
                    left, _right = split_stereo_sbs(img)
                    img = left

                # Simple bright-object centroid tracker (replace with YuNet/YOLO/MediaPipe!)
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                _, _, _, max_loc = cv2.minMaxLoc(cv2.GaussianBlur(gray, (15, 15), 0))
                h, w = gray.shape[:2]
                err_x = (max_loc[0] - w * 0.5) / (w * 0.5)   # -1..+1
                err_y = (h * 0.5 - max_loc[1]) / (h * 0.5)   # -1..+1

                if abs(err_x) > 0.12 or abs(err_y) > 0.12:
                    pan_cmd = max(-168.0, min(168.0, pan_cmd - err_x * 6.0))
                    tilt_cmd = max(-60.0, min(35.0, tilt_cmd + err_y * 4.0))
                    head.look_at(pan_deg=pan_cmd, tilt_deg=tilt_cmd, eye_first_gaze=True)

                cv2.circle(img, max_loc, 12, (0, 255, 255), 2)
                cv2.imshow("CotBot OpenCV Tracker", img)
                if (cv2.waitKey(1) & 0xFF) == ord("q"):
                    break
                time.sleep(0.03)
        cv2.destroyAllWindows()
        head.park()


if __name__ == "__main__":
    main()
