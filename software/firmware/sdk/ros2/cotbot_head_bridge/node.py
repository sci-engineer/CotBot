# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""ROS 2 Humble/Jazzy bridge node scaffold for CotBot Head Protocol v1.

Requires `rclpy` + `sensor_msgs` + `geometry_msgs` + `std_msgs` inside a sourced ROS 2 workspace.
"""

from __future__ import annotations

import math

from cotbot_head.client import CotBotHeadClient


def run_ros2_bridge(head_url: str = "http://10.42.0.2:8080", token: str | None = None) -> None:
    import rclpy  # type: ignore
    from geometry_msgs.msg import Vector3  # type: ignore
    from rclpy.node import Node  # type: ignore
    from sensor_msgs.msg import Imu, JointState  # type: ignore
    from std_msgs.msg import Bool, String  # type: ignore

    class CotBotHeadBridgeNode(Node):
        def __init__(self) -> None:
            super().__init__("cotbot_head_bridge")
            self.client = CotBotHeadClient(head_url, token=token)
            self.caps = self.client.capabilities()
            imu_c = self.caps["sensors"]["imu"]
            self.get_logger().info(
                f"Connected to CotBot {self.caps['head_variant']} at {head_url} "
                f"(IMU={imu_c['model']}, processing={imu_c['processing_source']})"
            )

            self.pub_joints = self.create_publisher(JointState, "/cotbot/joint_states", 10)
            self.pub_imu = self.create_publisher(Imu, "/cotbot/imu/data", 10)
            self.pub_radar = self.create_publisher(Bool, "/cotbot/radar/present", 10)

            self.create_subscription(Vector3, "/cotbot/head/cmd_pose", self._on_cmd_pose, 10)
            self.create_subscription(String, "/cotbot/head/display_text", self._on_display_text, 10)
            self.create_timer(0.05, self._poll_sensors)

        def _on_cmd_pose(self, msg: Vector3) -> None:
            self.client.set_motion_target(pan_deg=float(msg.x), tilt_deg=float(msg.y))

        def _on_display_text(self, msg: String) -> None:
            self.client.display_text(msg.data)

        def _poll_sensors(self) -> None:
            snap = self.client.sensors_snapshot()
            now = self.get_clock().now().to_msg()

            js = JointState()
            js.header.stamp = now
            js.name = ["head_pan_joint", "head_tilt_joint"]
            js.position = [math.radians(snap["motion"]["pan_deg"]), math.radians(snap["motion"]["tilt_deg"])]
            self.pub_joints.publish(js)

            imu = Imu()
            imu.header.stamp = now
            imu.header.frame_id = "head_imu_link"
            imu_s = snap["imu"]
            if imu_s["has_processed"] and imu_s["processed"]:
                q = imu_s["processed"]["quat_xyzw"]
                imu.orientation.x, imu.orientation.y, imu.orientation.z, imu.orientation.w = q
            else:
                # ROS REP-145: orientation_covariance[0] = -1 signals raw-only IMU (no orientation estimate)
                imu.orientation_covariance[0] = -1.0
            if imu_s["has_raw"] and imu_s["raw"]:
                g = imu_s["raw"]["gyro_rad_s"]
                a = imu_s["raw"]["accel_m_s2"]
                imu.angular_velocity.x, imu.angular_velocity.y, imu.angular_velocity.z = g
                imu.linear_acceleration.x, imu.linear_acceleration.y, imu.linear_acceleration.z = a
            elif imu_s["has_processed"] and imu_s["processed"]:
                la = imu_s["processed"]["linear_accel_m_s2"]
                imu.linear_acceleration.x, imu.linear_acceleration.y, imu.linear_acceleration.z = la
            self.pub_imu.publish(imu)

            rad = Bool()
            rad.data = bool(snap["radar"]["present"])
            self.pub_radar.publish(rad)

    rclpy.init()
    node = CotBotHeadBridgeNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    run_ros2_bridge()
