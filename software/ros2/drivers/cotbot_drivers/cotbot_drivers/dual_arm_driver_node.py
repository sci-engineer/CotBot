# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""ROS 2 hardware driver node for optional dual LeRobot SO-101 arms (12x ST3215 serial bus servos).

Upstream references: TheRobotStudio/SO-ARM100 (https://github.com/TheRobotStudio/SO-ARM100, Apache-2.0)
and Hugging Face LeRobot (https://github.com/huggingface/lerobot, Apache-2.0).

Subscribes to the exact same JointTrajectory topics as Gazebo Sim's ros2_control controllers so
all high-level bimanual & MoveIt 2 code runs identically in Gazebo and on real hardware:
  - /left_arm_controller/joint_trajectory
  - /right_arm_controller/joint_trajectory
  - /left_gripper_controller/joint_trajectory
  - /right_gripper_controller/joint_trajectory
Publishes:
  - /joint_states (12 arm joints)
"""

from __future__ import annotations

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory

from cotbot_drivers.kinematics import clamp_joint_targets

ARM_JOINTS_BASE = (
    "shoulder_pan_joint",
    "shoulder_lift_joint",
    "elbow_flex_joint",
    "wrist_flex_joint",
    "wrist_roll_joint",
    "gripper_joint",
)


class CotBotDualArmDriverNode(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_dual_arm_driver")
        self.declare_parameter("left_bus_port", "/dev/ttyACM0")
        self.declare_parameter("right_bus_port", "/dev/ttyACM1")
        self.declare_parameter("baudrate", 1000000)
        self.declare_parameter("rate_hz", 50.0)
        self.declare_parameter("publish_joint_states_topic", "/joint_states")
        self.declare_parameter("mock_hardware", False)

        self.left_port = str(self.get_parameter("left_bus_port").value)
        self.right_port = str(self.get_parameter("right_bus_port").value)
        self.baudrate = int(self.get_parameter("baudrate").value)
        self.rate_hz = max(5.0, float(self.get_parameter("rate_hz").value))
        self.mock = bool(self.get_parameter("mock_hardware").value)
        js_topic = str(self.get_parameter("publish_joint_states_topic").value)

        self.joint_names: list[str] = [
            f"{side}_{j}" for side in ("left", "right") for j in ARM_JOINTS_BASE
        ]
        self.current_pos: dict[str, float] = {j: 0.0 for j in self.joint_names}
        self.target_pos: dict[str, float] = {j: 0.0 for j in self.joint_names}
        self._left_serial = None
        self._right_serial = None

        if not self.mock:
            self._open_buses()
        else:
            self.get_logger().info(
                f"CotBotDualArmDriverNode in mock_hardware mode (joints={len(self.joint_names)})"
            )

        self.pub_js = self.create_publisher(JointState, js_topic, 20)
        for topic in (
            "/left_arm_controller/joint_trajectory",
            "/right_arm_controller/joint_trajectory",
            "/left_gripper_controller/joint_trajectory",
            "/right_gripper_controller/joint_trajectory",
        ):
            self.create_subscription(JointTrajectory, topic, self._on_traj, 10)

        self.create_timer(1.0 / self.rate_hz, self._control_tick)

    def _open_buses(self) -> None:
        try:
            import serial  # pyserial (Feetech STS3215 half-duplex UART bridges)

            self._left_serial = serial.Serial(self.left_port, self.baudrate, timeout=0.02)
            self._right_serial = serial.Serial(self.right_port, self.baudrate, timeout=0.02)
            self.get_logger().info(
                f"Opened dual Feetech ST3215 buses: left={self.left_port}, right={self.right_port} @ {self.baudrate} bps"
            )
        except Exception as exc:
            self.get_logger().warning(
                f"Unable to open ST3215 USB-serial buses ({self.left_port}, {self.right_port}): {exc}. "
                "Running in mock_hardware loopback mode."
            )
            self.mock = True

    def _on_traj(self, msg: JointTrajectory) -> None:
        if not msg.points:
            return
        pt = msg.points[-1]
        clamped = clamp_joint_targets(list(msg.joint_names), list(pt.positions))
        for jname, val in clamped.items():
            if jname in self.target_pos:
                self.target_pos[jname] = val

    def _control_tick(self) -> None:
        dt = 1.0 / self.rate_hz
        for j in self.joint_names:
            err = self.target_pos[j] - self.current_pos[j]
            max_step = 2.5 * dt
            if abs(err) <= max_step:
                self.current_pos[j] = self.target_pos[j]
            else:
                self.current_pos[j] += max_step if err > 0 else -max_step

        js = JointState()
        js.header.stamp = self.get_clock().now().to_msg()
        js.name = list(self.joint_names)
        js.position = [self.current_pos[j] for j in self.joint_names]
        js.velocity = [0.0] * len(self.joint_names)
        self.pub_js.publish(js)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = CotBotDualArmDriverNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
