# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Eye-first CotBot HRI behavior node (works identically in Gazebo Sim and on real hardware).

- Listens to /cotbot/head/radar_presence & /cotbot/head/tof_min_range
- Drives subtle gaze animation via /cotbot/cmd/head_deg & LCD expressions via /cotbot/head/lcd_expression
- Looks gently down toward tabletop workspace when a nearby object (< 0.65 m) is detected
"""

from __future__ import annotations

import math

from geometry_msgs.msg import Vector3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
from std_msgs.msg import Bool, String


class CotBotHriBehaviorNode(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_hri_behavior")
        self.declare_parameter("idle_gaze_enabled", True)
        self.declare_parameter("near_object_m", 0.65)

        self.idle_enabled = bool(self.get_parameter("idle_gaze_enabled").value)
        self.near_m = float(self.get_parameter("near_object_m").value)

        self.human_present = False
        self.last_tof_m = 2.0
        self.phase = 0.0
        self.last_expr = ""

        self.pub_head = self.create_publisher(Vector3, "/cotbot/cmd/head_deg", 10)
        self.pub_expr = self.create_publisher(String, "/cotbot/head/lcd_expression", 10)
        self.pub_text = self.create_publisher(String, "/cotbot/head/lcd_text", 10)

        self.create_subscription(Bool, "/cotbot/head/radar_presence", self._on_radar, 10)
        self.create_subscription(Range, "/cotbot/head/tof_min_range", self._on_tof, 10)
        self.create_timer(1.0, self._tick)
        self.get_logger().info("CotBotHriBehaviorNode active.")

    def _on_radar(self, msg: Bool) -> None:
        prev = self.human_present
        self.human_present = bool(msg.data)
        if self.human_present and not prev:
            self._set_expr("happy")
            txt = String()
            txt.data = "Hello! CotBot ready."
            self.pub_text.publish(txt)

    def _on_tof(self, msg: Range) -> None:
        if msg.range > 0.0:
            self.last_tof_m = float(msg.range)

    def _set_expr(self, expr: str) -> None:
        if expr != self.last_expr:
            self.last_expr = expr
            msg = String()
            msg.data = expr
            self.pub_expr.publish(msg)

    def _tick(self) -> None:
        if not self.idle_enabled:
            return
        self.phase += 0.35
        cmd = Vector3()
        if self.last_tof_m < self.near_m:
            self._set_expr("curious")
            cmd.x = 0.0
            cmd.y = -24.0  # Look down toward workspace / object
            cmd.z = 0.9
        elif self.human_present:
            self._set_expr("listening")
            cmd.x = 6.0 * math.sin(self.phase)
            cmd.y = 4.0 * math.cos(self.phase * 0.7)
            cmd.z = 0.9
        else:
            self._set_expr("neutral")
            cmd.x = 12.0 * math.sin(self.phase * 0.5)
            cmd.y = 0.0
            cmd.z = 1.0
        self.pub_head.publish(cmd)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = CotBotHriBehaviorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
