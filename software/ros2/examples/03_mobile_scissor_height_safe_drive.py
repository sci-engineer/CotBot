#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""ROS 2 Example 3: Diff-Drive Mobile Base + TR12x2 Scissor Lift Height-Safe Kitchen Approach."""

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Float64


class MobileScissorDemo(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_mobile_scissor_demo")
        self.vel_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.lift_pub = self.create_publisher(Float64, "/cotbot/scissor_lift/target_m", 10)
        # Stage sequence: (label, lift_m, vx_mps, wz_rps)
        self.stages = [
            ("drive_bed_low_cg", 0.000, 0.40, 0.00),
            ("approach_desk", 0.050, 0.25, 0.00),
            ("raise_kitchen_counter", 0.150, 0.00, 0.00),
            ("fine_dock_kitchen", 0.150, 0.15, 0.00),
            ("stop_and_lower_drive", 0.000, 0.00, 0.00),
        ]
        self.idx = 0
        self.timer = self.create_timer(3.0, self._tick)

    def _tick(self) -> None:
        label, lift_m, vx, wz = self.stages[self.idx % len(self.stages)]
        self.lift_pub.publish(Float64(data=lift_m))
        tw = Twist()
        tw.linear.x = vx
        tw.angular.z = wz
        self.vel_pub.publish(tw)
        self.get_logger().info(f"[{label}] lift={lift_m:.3f} m | cmd_vel=({vx:.2f} m/s, {wz:.2f} rad/s)")
        self.idx += 1


def main() -> None:
    rclpy.init()
    node = MobileScissorDemo()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
