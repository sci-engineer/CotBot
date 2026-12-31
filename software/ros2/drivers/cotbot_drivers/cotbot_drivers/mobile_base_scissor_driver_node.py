# SPDX-License-Identifier: Apache-2.0
"""ROS 2 Driver Node for CotBot(TM) v02.00 Diff-Drive Mobility Base & TR12x2 Scissor Lift (Height-Safe).

Author: Mandeep Singh Bhatia (Founder, sci.engineer(TM))
Subscribes: /cmd_vel (geometry_msgs/Twist), /cotbot/scissor_lift/target_m (std_msgs/Float64)
Publishes:  /odom (nav_msgs/Odometry), /joint_states (sensor_msgs/JointState)
"""

from __future__ import annotations

import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64

from cotbot_drivers.kinematics import (
    SCISSOR_STROKE_MAX_M,
    TRACK_WIDTH_M,
    WHEEL_RADIUS_M,
    clamp_joint,
    safety_limits_for_lift,
)


class MobileBaseScissorDriverNode(Node):
    def __init__(self) -> None:
        super().__init__("mobile_base_scissor_driver")
        self.declare_parameter("mock_hardware", True)
        self.declare_parameter("serial_port", "/dev/ttyUSB0")
        self.mock = bool(self.get_parameter("mock_hardware").value)

        self.req_v = 0.0
        self.req_w = 0.0
        self.cur_v = 0.0
        self.lift_target_m = 0.0
        self.lift_cur_m = 0.0
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.wl_pos = 0.0
        self.wr_pos = 0.0

        self.odom_pub = self.create_publisher(Odometry, "/odom", 10)
        self.js_pub = self.create_publisher(JointState, "/joint_states", 10)
        self.create_subscription(Twist, "/cmd_vel", self._on_twist, 10)
        self.create_subscription(Float64, "/cotbot/scissor_lift/target_m", self._on_lift, 10)
        self.timer = self.create_timer(0.02, self._step)  # 50 Hz
        self.get_logger().info(f"Diff-Drive + Scissor Lift driver started (mock_hardware={self.mock})")

    def _on_twist(self, msg: Twist) -> None:
        self.req_v = float(msg.linear.x)
        self.req_w = float(msg.angular.z)

    def _on_lift(self, msg: Float64) -> None:
        self.lift_target_m = clamp_joint("scissor_lift_joint", float(msg.data))

    def _step(self) -> None:
        dt = 0.02
        # Smooth scissor lift motion capped at 0.015 m/s (TR12x2 leadscrew)
        err_h = self.lift_target_m - self.lift_cur_m
        dh = max(-0.015 * dt, min(0.015 * dt, err_h))
        self.lift_cur_m = max(0.0, min(SCISSOR_STROKE_MAX_M, self.lift_cur_m + dh))

        # Enforce mandatory height-aware velocity & deceleration safety limits
        max_v, max_a, max_w = safety_limits_for_lift(self.lift_cur_m)
        tv = max(-max_v, min(max_v, self.req_v))
        tw = max(-max_w, min(max_w, self.req_w))
        dv = max(-max_a * dt, min(max_a * dt, tv - self.cur_v))
        self.cur_v += dv

        wl = (self.cur_v - 0.5 * TRACK_WIDTH_M * tw) / WHEEL_RADIUS_M
        wr = (self.cur_v + 0.5 * TRACK_WIDTH_M * tw) / WHEEL_RADIUS_M
        self.wl_pos += wl * dt
        self.wr_pos += wr * dt

        self.x += self.cur_v * math.cos(self.yaw + 0.5 * tw * dt) * dt
        self.y += self.cur_v * math.sin(self.yaw + 0.5 * tw * dt) * dt
        self.yaw += tw * dt

        now = self.get_clock().now().to_msg()
        odom = Odometry()
        odom.header.stamp = now
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_footprint"
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.orientation.z = math.sin(0.5 * self.yaw)
        odom.pose.pose.orientation.w = math.cos(0.5 * self.yaw)
        odom.twist.twist.linear.x = self.cur_v
        odom.twist.twist.angular.z = tw
        self.odom_pub.publish(odom)

        js = JointState()
        js.header.stamp = now
        js.name = ["left_wheel_joint", "right_wheel_joint", "scissor_lift_joint"]
        js.position = [self.wl_pos, self.wr_pos, self.lift_cur_m]
        self.js_pub.publish(js)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = MobileBaseScissorDriverNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
