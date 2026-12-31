#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""ROS 2 Example 2: Dual AM-ARM200 (6+1 DOF) Coordinated Tabletop/Mobile Wave & Pick Pose."""

import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class DualAM200WaveDemo(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_am200_wave_demo")
        self.pub = self.create_publisher(JointState, "/cotbot/arms/command", 10)
        self.step = 0
        self.timer = self.create_timer(1.5, self._tick)

    def _tick(self) -> None:
        wave = 0.35 * math.sin(self.step * 0.8)
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = [
            "left_shoulder_pan_joint", "left_shoulder_lift_joint", "left_elbow_flex_joint",
            "left_wrist_flex_joint", "left_wrist_yaw_joint", "left_wrist_roll_joint", "left_gripper_joint",
            "right_shoulder_pan_joint", "right_shoulder_lift_joint", "right_elbow_flex_joint",
            "right_wrist_flex_joint", "right_wrist_yaw_joint", "right_wrist_roll_joint", "right_gripper_joint",
        ]
        msg.position = [
            0.20, -0.30, 0.60, 0.45, wave, 0.0, 0.50,
            -0.20, -0.30, 0.60, 0.45, -wave, 0.0, 0.50,
        ]
        self.pub.publish(msg)
        self.get_logger().info(f"Published Dual AM-ARM200 wave step={self.step} (wrist_yaw={wave:+.2f} rad)")
        self.step += 1


def main() -> None:
    rclpy.init()
    node = DualAM200WaveDemo()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
