#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Example 05 (ROS 2 Humble/Jazzy): Full CotBot Head ROS 2 node powered by `cotbot_host`.

Publishes:
  - /cotbot/joint_states   (sensor_msgs/JointState)
  - /cotbot/imu/data       (sensor_msgs/Imu — sets REP-145 orientation_covariance[0]=-1 if raw-only!)
  - /cotbot/tof/ranges     (std_msgs/Float32MultiArray — 64 zones in metres)
  - /cotbot/radar/present  (std_msgs/Bool)
  - /cotbot/cam0/image_raw (sensor_msgs/Image — when opencv-python + cv_bridge are installed)
Subscribes:
  - /cotbot/head/cmd_pose      (geometry_msgs/Vector3: x=pan_deg, y=tilt_deg, z=max_vel_deg_s)
  - /cotbot/head/display_text  (std_msgs/String)
"""

import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cotbot_host import CotBotHead


def main() -> None:
    import rclpy  # type: ignore
    from geometry_msgs.msg import Vector3  # type: ignore
    from rclpy.node import Node  # type: ignore
    from sensor_msgs.msg import Image, Imu, JointState  # type: ignore
    from std_msgs.msg import Bool, Float32MultiArray, String  # type: ignore

    url = os.environ.get("COTBOT_HEAD_URL", "http://10.42.0.2:8080")
    token = os.environ.get("COTBOT_API_TOKEN")

    class CotBotHostRos2Node(Node):
        def __init__(self) -> None:
            super().__init__("cotbot_host_node")
            self.head = CotBotHead(url, token=token)
            self.head.connect(start_telemetry=True)
            s = self.head.summary()
            self.get_logger().info(f"Connected to CotBot {s['head_variant']} (IMU={s['imu_model']}/{s['imu_processing_source']})")

            self.pub_js = self.create_publisher(JointState, "/cotbot/joint_states", 10)
            self.pub_imu = self.create_publisher(Imu, "/cotbot/imu/data", 10)
            self.pub_tof = self.create_publisher(Float32MultiArray, "/cotbot/tof/ranges", 10)
            self.pub_rad = self.create_publisher(Bool, "/cotbot/radar/present", 10)
            self.pub_img = self.create_publisher(Image, "/cotbot/cam0/image_raw", 5)

            self.create_subscription(Vector3, "/cotbot/head/cmd_pose", self._on_cmd_pose, 10)
            self.create_subscription(String, "/cotbot/head/display_text", self._on_text, 10)
            self.create_timer(0.05, self._publish_telemetry)

            self.video = self.head.open_video_stream("cam0", prefer_rtsp=True).start()
            self._bridge = None
            try:
                from cv_bridge import CvBridge  # type: ignore
                self._bridge = CvBridge()
                self.create_timer(0.05, self._publish_image)
            except ImportError:
                self.get_logger().warn("cv_bridge not installed; skipping /cotbot/cam0/image_raw publication")

        def _on_cmd_pose(self, msg: Vector3) -> None:
            vel = float(msg.z) if msg.z > 1.0 else 120.0
            self.head.look_at(pan_deg=float(msg.x), tilt_deg=float(msg.y), max_vel_deg_s=vel)

        def _on_text(self, msg: String) -> None:
            self.head.show_text(msg.data, title="ROS 2")

        def _publish_telemetry(self) -> None:
            st = self.head.state.to_dict()
            now = self.get_clock().now().to_msg()

            mot = st.get("motion") or {}
            js = JointState()
            js.header.stamp = now
            js.name = ["head_pan_joint", "head_tilt_joint"]
            js.position = [math.radians(mot.get("pan_deg", 0.0)), math.radians(mot.get("tilt_deg", 0.0))]
            self.pub_js.publish(js)

            imu_d = st.get("imu")
            if imu_d:
                imu = Imu()
                imu.header.stamp = now
                imu.header.frame_id = "head_imu_link"
                if imu_d["has_processed"] and imu_d["processed"]:
                    q = imu_d["processed"]["quat_xyzw"]
                    imu.orientation.x, imu.orientation.y, imu.orientation.z, imu.orientation.w = q
                else:
                    imu.orientation_covariance[0] = -1.0  # REP-145 raw-only marker
                if imu_d["has_raw"] and imu_d["raw"]:
                    g, a = imu_d["raw"]["gyro_rad_s"], imu_d["raw"]["accel_m_s2"]
                    imu.angular_velocity.x, imu.angular_velocity.y, imu.angular_velocity.z = g
                    imu.linear_acceleration.x, imu.linear_acceleration.y, imu.linear_acceleration.z = a
                self.pub_imu.publish(imu)

            dists = (st.get("tof") or {}).get("distance_mm", [])
            if dists:
                tof_msg = Float32MultiArray()
                tof_msg.data = [float(mm) / 1000.0 for mm in dists]
                self.pub_tof.publish(tof_msg)

            rad = Bool()
            rad.data = bool((st.get("radar") or {}).get("present", False))
            self.pub_rad.publish(rad)

        def _publish_image(self) -> None:
            vf = self.video.read(timeout_s=0.01)
            if vf is not None and vf.image is not None and self._bridge is not None:
                msg = self._bridge.cv2_to_imgmsg(vf.image, encoding="bgr8")
                msg.header.stamp = self.get_clock().now().to_msg()
                msg.header.frame_id = "head_cam0_optical_frame"
                self.pub_img.publish(msg)

        def shutdown(self) -> None:
            self.video.stop()
            self.head.close()

    rclpy.init()
    node = CotBotHostRos2Node()
    try:
        rclpy.spin(node)
    finally:
        node.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
