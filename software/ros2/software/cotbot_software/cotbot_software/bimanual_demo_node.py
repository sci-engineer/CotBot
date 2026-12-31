# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Coordinated CotBot tabletop bimanual SO-101 + Arduino head demo sequence.

Works identically in Gazebo Sim and on real CotBot hardware via teleop_manager_node topics.
"""

from __future__ import annotations

from geometry_msgs.msg import Vector3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class CotBotBimanualDemoNode(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_bimanual_demo")
        self.declare_parameter("step_period_s", 3.5)
        period = float(self.get_parameter("step_period_s").value)

        self.pub_preset = self.create_publisher(String, "/cotbot/cmd/arm_preset", 10)
        self.pub_head = self.create_publisher(Vector3, "/cotbot/cmd/head_deg", 10)

        self.sequence = [
            ("ready", (0.0, -10.0)),
            ("wave", (18.0, 6.0)),
            ("tabletop_reach", (0.0, -30.0)),
            ("home", (0.0, 0.0)),
        ]
        self.idx = 0
        self.create_timer(period, self._step)
        self.get_logger().info("CotBotBimanualDemoNode cycling through safe tabletop bimanual presets.")

    def _step(self) -> None:
        preset, (pan_deg, tilt_deg) = self.sequence[self.idx % len(self.sequence)]
        self.idx += 1

        p = String()
        p.data = preset
        self.pub_preset.publish(p)

        h = Vector3(x=float(pan_deg), y=float(tilt_deg), z=1.2)
        self.pub_head.publish(h)
        self.get_logger().info(f"Demo step -> preset={preset}, head=({pan_deg:.0f},{tilt_deg:.0f})deg")


def main(args=None) -> None:
    rclpy.init(args=args)
    node = CotBotBimanualDemoNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
