# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Unified high-level CotBot teleop & preset command manager (identical on Gazebo & hardware).

Topics subscribed:
  - /cotbot/cmd/head_deg (geometry_msgs/Vector3: x=pan_deg, y=tilt_deg, z=duration_s)
  - /cotbot/cmd/arm_preset (std_msgs/String: home | ready | wave | tabletop_reach)
"""

from __future__ import annotations

import math

from builtin_interfaces.msg import Duration
from geometry_msgs.msg import Vector3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

ARM_PRESETS_RAD: dict[str, dict[str, list[float]]] = {
    "home": {
        "left": [0.0, 0.0, 0.0, 0.0, 0.0],
        "right": [0.0, 0.0, 0.0, 0.0, 0.0],
        "grippers": [0.0, 0.0],
    },
    "ready": {
        "left": [0.0, -0.35, 0.60, 0.50, 0.0],
        "right": [0.0, -0.35, 0.60, 0.50, 0.0],
        "grippers": [0.25, 0.25],
    },
    "wave": {
        "left": [0.0, -0.35, 0.60, 0.50, 0.0],
        "right": [-0.35, -0.85, 0.35, -0.25, 0.40],
        "grippers": [0.10, 0.70],
    },
    "tabletop_reach": {
        "left": [0.18, 0.25, 0.45, 0.40, 0.0],
        "right": [-0.18, 0.25, 0.45, 0.40, 0.0],
        "grippers": [0.55, 0.55],
    },
}


def make_trajectory(joints: list[str], positions: list[float], duration_s: float = 1.0) -> JointTrajectory:
    msg = JointTrajectory()
    msg.joint_names = list(joints)
    pt = JointTrajectoryPoint()
    pt.positions = [float(p) for p in positions]
    sec = int(max(0.05, duration_s))
    nsec = int((max(0.05, duration_s) - sec) * 1e9)
    pt.time_from_start = Duration(sec=sec, nanosec=nsec)
    msg.points.append(pt)
    return msg


class CotBotTeleopManagerNode(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_teleop_manager")
        self.pub_head = self.create_publisher(JointTrajectory, "/head_controller/joint_trajectory", 10)
        self.pub_l_arm = self.create_publisher(JointTrajectory, "/left_arm_controller/joint_trajectory", 10)
        self.pub_r_arm = self.create_publisher(JointTrajectory, "/right_arm_controller/joint_trajectory", 10)
        self.pub_l_grip = self.create_publisher(JointTrajectory, "/left_gripper_controller/joint_trajectory", 10)
        self.pub_r_grip = self.create_publisher(JointTrajectory, "/right_gripper_controller/joint_trajectory", 10)

        self.create_subscription(Vector3, "/cotbot/cmd/head_deg", self._on_head_deg, 10)
        self.create_subscription(String, "/cotbot/cmd/arm_preset", self._on_arm_preset, 10)
        self.get_logger().info("CotBotTeleopManagerNode ready (head_deg, arm_preset).")

    def _on_head_deg(self, msg: Vector3) -> None:
        pan = math.radians(max(-168.0, min(168.0, float(msg.x))))
        tilt = math.radians(max(-60.0, min(35.0, float(msg.y))))
        dur = float(msg.z) if msg.z > 0.05 else 0.8
        self.pub_head.publish(make_trajectory(["head_pan_joint", "head_tilt_joint"], [pan, tilt], dur))

    def _on_arm_preset(self, msg: String) -> None:
        key = msg.data.strip().lower()
        preset = ARM_PRESETS_RAD.get(key)
        if not preset:
            self.get_logger().warning(f"Unknown arm_preset '{key}'; valid: {sorted(ARM_PRESETS_RAD)}")
            return
        self.pub_l_arm.publish(
            make_trajectory(
                [
                    "left_shoulder_pan_joint",
                    "left_shoulder_lift_joint",
                    "left_elbow_flex_joint",
                    "left_wrist_flex_joint",
                    "left_wrist_roll_joint",
                ],
                preset["left"],
                1.5,
            )
        )
        self.pub_r_arm.publish(
            make_trajectory(
                [
                    "right_shoulder_pan_joint",
                    "right_shoulder_lift_joint",
                    "right_elbow_flex_joint",
                    "right_wrist_flex_joint",
                    "right_wrist_roll_joint",
                ],
                preset["right"],
                1.5,
            )
        )
        self.pub_l_grip.publish(make_trajectory(["left_gripper_joint"], [preset["grippers"][0]], 0.8))
        self.pub_r_grip.publish(make_trajectory(["right_gripper_joint"], [preset["grippers"][1]], 0.8))


def main(args=None) -> None:
    rclpy.init(args=args)
    node = CotBotTeleopManagerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
