#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Example 06 (ROS 2 + OpenCV): Perception node subscribing to /cotbot/cam0/image_raw and commanding gaze."""


def main() -> None:
    import cv2  # type: ignore
    import rclpy  # type: ignore
    from cv_bridge import CvBridge  # type: ignore
    from geometry_msgs.msg import Vector3  # type: ignore
    from rclpy.node import Node  # type: ignore
    from sensor_msgs.msg import Image  # type: ignore

    class CotBotRos2Follower(Node):
        def __init__(self) -> None:
            super().__init__("cotbot_ros2_follower")
            self.bridge = CvBridge()
            self.pan = 0.0
            self.tilt = 0.0
            self.pub_cmd = self.create_publisher(Vector3, "/cotbot/head/cmd_pose", 10)
            self.create_subscription(Image, "/cotbot/cam0/image_raw", self._on_img, 5)

        def _on_img(self, msg: Image) -> None:
            bgr = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            _, _, _, max_loc = cv2.minMaxLoc(cv2.GaussianBlur(gray, (15, 15), 0))
            h, w = gray.shape[:2]
            err_x = (max_loc[0] - w * 0.5) / (w * 0.5)
            err_y = (h * 0.5 - max_loc[1]) / (h * 0.5)
            if abs(err_x) > 0.12 or abs(err_y) > 0.12:
                self.pan = max(-168.0, min(168.0, self.pan - err_x * 5.0))
                self.tilt = max(-60.0, min(35.0, self.tilt + err_y * 3.5))
                cmd = Vector3(x=self.pan, y=self.tilt, z=100.0)
                self.pub_cmd.publish(cmd)

    rclpy.init()
    node = CotBotRos2Follower()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
