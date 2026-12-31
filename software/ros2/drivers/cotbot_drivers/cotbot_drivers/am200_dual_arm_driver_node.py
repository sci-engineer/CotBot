# SPDX-License-Identifier: Apache-2.0
"""ROS 2 Driver Node for CotBot(TM) v02.00 Dual AM-ARM200 (14x Feetech STS3095/STS3215) in mock or hardware mode.

Author: Mandeep Singh Bhatia (Founder, sci.engineer(TM))
Subscribes: /cotbot/arms/command (sensor_msgs/JointState)
Publishes:  /joint_states (sensor_msgs/JointState)
"""

from __future__ import annotations

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from cotbot_drivers.kinematics import clamp_joint

AM200_JOINTS = [
    f"{side}_{j}"
    for side in ("left", "right")
    for j in (
        "shoulder_pan_joint",
        "shoulder_lift_joint",
        "elbow_flex_joint",
        "wrist_flex_joint",
        "wrist_yaw_joint",
        "wrist_roll_joint",
        "gripper_joint",
    )
]


class AM200DualArmDriverNode(Node):
    def __init__(self) -> None:
        super().__init__("am200_dual_arm_driver")
        self.declare_parameter("mock_hardware", True)
        self.declare_parameter("left_port", "/dev/ttyACM0")
        self.declare_parameter("right_port", "/dev/ttyACM1")
        self.mock = bool(self.get_parameter("mock_hardware").value)
        self.pos = {j: 0.0 for j in AM200_JOINTS}

        self.pub = self.create_publisher(JointState, "/joint_states", 10)
        self.sub = self.create_subscription(JointState, "/cotbot/arms/command", self._on_cmd, 10)
        self.timer = self.create_timer(0.02, self._publish_state)  # 50 Hz
        self.get_logger().info(f"AM-ARM200 Dual-Arm driver started (mock_hardware={self.mock}, 14 joints)")

    def _on_cmd(self, msg: JointState) -> None:
        for name, val in zip(msg.name, msg.position):
            if name in self.pos:
                self.pos[name] = clamp_joint(name, val)

    def _publish_state(self) -> None:
        js = JointState()
        js.header.stamp = self.get_clock().now().to_msg()
        js.name = list(AM200_JOINTS)
        js.position = [self.pos[j] for j in AM200_JOINTS]
        self.pub.publish(js)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = AM200DualArmDriverNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
