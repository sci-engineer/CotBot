# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""ROS 2 hardware driver node for CotBot Arduino UNO Q / ESP32-P4 streaming heads.

Bridges the authenticated CotBot Head REST/WebSocket API (`cotbot_host.CotBotHead`)
to standard ROS 2 topics matching Gazebo Sim:
  Publishes:
    - /joint_states (head_pan_joint, head_tilt_joint)
    - /cotbot/head/imu (sensor_msgs/Imu, REP-145 raw vs fused covariance-aware)
    - /cotbot/head/tof_min_range (sensor_msgs/Range)
    - /cotbot/head/radar_presence (std_msgs/Bool)
    - /cotbot/head/capabilities (std_msgs/String JSON)
  Subscribes:
    - /head_controller/joint_trajectory (trajectory_msgs/JointTrajectory)
    - /cotbot/head/lcd_text (std_msgs/String)
    - /cotbot/head/lcd_expression (std_msgs/String)
"""

from __future__ import annotations

import json
import math
import os
from typing import Any

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu, JointState, Range
from std_msgs.msg import Bool, String
from trajectory_msgs.msg import JointTrajectory

from cotbot_drivers.kinematics import clamp_joint


class CotBotHeadDriverNode(Node):
    def __init__(self) -> None:
        super().__init__("cotbot_head_driver")
        self.declare_parameter("head_url", os.environ.get("COTBOT_HEAD_URL", "http://192.168.7.2:8080"))
        self.declare_parameter("token", os.environ.get("COTBOT_TOKEN", ""))
        self.declare_parameter("poll_hz", 20.0)
        self.declare_parameter("publish_joint_states_topic", "/joint_states")
        self.declare_parameter("mock_hardware", False)

        self.head_url = str(self.get_parameter("head_url").value)
        self.token = str(self.get_parameter("token").value)
        self.poll_hz = max(1.0, float(self.get_parameter("poll_hz").value))
        self.mock = bool(self.get_parameter("mock_hardware").value)
        js_topic = str(self.get_parameter("publish_joint_states_topic").value)

        self._pan_rad = 0.0
        self._tilt_rad = 0.0
        self._head: Any = None

        self.pub_js = self.create_publisher(JointState, js_topic, 10)
        self.pub_imu = self.create_publisher(Imu, "/cotbot/head/imu", 20)
        self.pub_tof = self.create_publisher(Range, "/cotbot/head/tof_min_range", 10)
        self.pub_radar = self.create_publisher(Bool, "/cotbot/head/radar_presence", 10)
        self.pub_caps = self.create_publisher(String, "/cotbot/head/capabilities", 1)

        self.create_subscription(JointTrajectory, "/head_controller/joint_trajectory", self._on_traj, 10)
        self.create_subscription(String, "/cotbot/head/lcd_text", self._on_lcd_text, 10)
        self.create_subscription(String, "/cotbot/head/lcd_expression", self._on_lcd_expr, 10)

        if not self.mock:
            self._connect_head()
        else:
            self.get_logger().info("CotBotHeadDriverNode running in mock_hardware mode.")

        self.create_timer(1.0 / self.poll_hz, self._poll_tick)

    def _connect_head(self) -> None:
        try:
            from cotbot_host import CotBotHead  # installed from host-software/

            self._head = CotBotHead(self.head_url, token=self.token)
            self._head.connect()
            caps = self._head.capabilities or {}
            msg = String()
            msg.data = json.dumps(caps)
            self.pub_caps.publish(msg)
            self.get_logger().info(
                f"Connected to CotBot Head at {self.head_url} "
                f"(variant={caps.get('head_variant', 'unknown')}, imu_mode={caps.get('imu', {}).get('mode', 'unknown')})"
            )
        except Exception as exc:
            self.get_logger().error(
                f"Failed to connect to CotBot Head at {self.head_url}: {exc}. "
                "Falling back to mock_hardware telemetry until restarted."
            )
            self.mock = True
            self._head = None

    def _on_traj(self, msg: JointTrajectory) -> None:
        if not msg.points:
            return
        pt = msg.points[-1]
        targets = dict(zip(msg.joint_names, pt.positions))
        if "head_pan_joint" in targets:
            self._pan_rad = clamp_joint("head_pan_joint", targets["head_pan_joint"])
        if "head_tilt_joint" in targets:
            self._tilt_rad = clamp_joint("head_tilt_joint", targets["head_tilt_joint"])

        if self._head is not None and not self.mock:
            try:
                self._head.move_head(
                    pan_deg=math.degrees(self._pan_rad),
                    tilt_deg=math.degrees(self._tilt_rad),
                )
            except Exception as exc:
                self.get_logger().warning(f"move_head failed: {exc}")

    def _on_lcd_text(self, msg: String) -> None:
        if self._head is not None and not self.mock:
            try:
                self._head.display_text(msg.data)
            except Exception as exc:
                self.get_logger().warning(f"display_text failed: {exc}")

    def _on_lcd_expr(self, msg: String) -> None:
        if self._head is not None and not self.mock:
            try:
                self._head.set_expression(msg.data)
            except Exception as exc:
                self.get_logger().warning(f"set_expression failed: {exc}")

    def _poll_tick(self) -> None:
        now = self.get_clock().now().to_msg()
        imu_msg = Imu()
        imu_msg.header.stamp = now
        imu_msg.header.frame_id = "head_imu_link"

        tof_m = 1.5
        radar_present = False

        if self._head is not None and not self.mock:
            try:
                st = self._head.refresh_state()
                self._pan_rad = math.radians(st.pan_deg)
                self._tilt_rad = math.radians(st.tilt_deg)
                imu = st.imu
                imu_msg.linear_acceleration.x = float(imu.accel_mps2[0])
                imu_msg.linear_acceleration.y = float(imu.accel_mps2[1])
                imu_msg.linear_acceleration.z = float(imu.accel_mps2[2])
                imu_msg.angular_velocity.x = float(imu.gyro_rps[0])
                imu_msg.angular_velocity.y = float(imu.gyro_rps[1])
                imu_msg.angular_velocity.z = float(imu.gyro_rps[2])
                if imu.has_orientation and imu.quat_xyzw is not None:
                    imu_msg.orientation.x = float(imu.quat_xyzw[0])
                    imu_msg.orientation.y = float(imu.quat_xyzw[1])
                    imu_msg.orientation.z = float(imu.quat_xyzw[2])
                    imu_msg.orientation.w = float(imu.quat_xyzw[3])
                    imu_msg.orientation_covariance[0] = 0.0025
                    imu_msg.orientation_covariance[4] = 0.0025
                    imu_msg.orientation_covariance[8] = 0.0025
                else:
                    # REP-145: raw-only IMU must mark orientation unavailable via covariance[0] = -1
                    imu_msg.orientation.w = 1.0
                    imu_msg.orientation_covariance[0] = -1.0
                tof_m = float(st.tof_min_m)
                radar_present = bool(st.radar_present)
            except Exception as exc:
                self.get_logger().warning(f"Head telemetry poll error: {exc}", throttle_duration_sec=5.0)
                imu_msg.orientation.w = 1.0
                imu_msg.linear_acceleration.z = 9.80665
        else:
            imu_msg.orientation.w = 1.0
            imu_msg.linear_acceleration.z = 9.80665

        js = JointState()
        js.header.stamp = now
        js.name = ["head_pan_joint", "head_tilt_joint"]
        js.position = [self._pan_rad, self._tilt_rad]
        js.velocity = [0.0, 0.0]
        self.pub_js.publish(js)
        self.pub_imu.publish(imu_msg)

        rng = Range()
        rng.header.stamp = now
        rng.header.frame_id = "head_tof_link"
        rng.radiation_type = Range.INFRARED
        rng.field_of_view = 0.785
        rng.min_range = 0.05
        rng.max_range = 4.0
        rng.range = max(rng.min_range, min(rng.max_range, tof_m))
        self.pub_tof.publish(rng)

        rad = Bool()
        rad.data = radar_present
        self.pub_radar.publish(rad)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = CotBotHeadDriverNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
