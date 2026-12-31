#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""ROS 2 Example 1: Sweep CotBot(TM) v02.00 Hybrid Head Pan/Tilt (+-135 deg pan, -60..+35 deg tilt)."""

import math
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Vector3


class HeadLookDemo(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_head_look_demo")
        self.pub = self.create_publisher(Vector3, "/cotbot/cmd/head_deg", 10)
        self.poses = [(0.0, 0.0), (35.0, -15.0), (-35.0, -15.0), (0.0, -35.0), (0.0, 0.0)]
        self.idx = 0
        self.timer = self.create_timer(2.0, self._tick)

    def _tick(self) -> None:
        pan, tilt = self.poses[self.idx % len(self.poses)]
        msg = Vector3(x=pan, y=tilt, z=1.0)
        self.pub.publish(msg)
        self.get_logger().info(f"Head look -> pan={pan:+.1f} deg, tilt={tilt:+.1f} deg")
        self.idx += 1


def main() -> None:
    rclpy.init()
    node = HeadLookDemo()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
