# CotBot Head ROS 2 (Humble/Jazzy) & Gazebo Bridge (`firmware/sdk/ros2/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0

Thin transport-agnostic ROS 2 bridge node connecting any CotBot Head (`mcu-mod`, `ard-mod`, or `--sim`) over USB-NCM or Wi-Fi to standard ROS 2 / Gazebo topics.

## Topic Mapping

| Direction | ROS 2 Topic | Message Type | Source / Target on CotBot Head |
|---|---|---|---|
| Publish | `/cotbot/joint_states` | `sensor_msgs/JointState` | `head_pan_joint`, `head_tilt_joint` from `/v1/ws` `telemetry.motion` |
| Publish | `/cotbot/imu/data` | `sensor_msgs/Imu` | `BNO085` 9-DOF quaternion/gyro/accel from `telemetry.imu` |
| Publish | `/cotbot/tof/ranges` | `std_msgs/Float32MultiArray` | `VL53L5CX` 8×8 depth grid (`m`) from `telemetry.tof` |
| Publish | `/cotbot/radar/present` | `std_msgs/Bool` | `HLK-LD2420` presence flag from `telemetry.radar` |
| Publish | `/cotbot/cam0/image_raw` *(+ `cam1`)* | `sensor_msgs/Image` | H.264 RTSP stream (`:8554/cam0`, `:8554/cam1`) via OpenCV/GStreamer |
| Subscribe | `/cotbot/head/cmd_pose` | `geometry_msgs/Vector3` (`x=pan_deg, y=tilt_deg`) | `/v1/ws` `motion.target` |
| Subscribe | `/cotbot/head/display_text` | `std_msgs/String` | `POST /v1/display/text` |

> **Gazebo Workflow:** Run `cotbot-head-daemon --sim` alongside `ros_gz_bridge` to test full LLM/MCP, OpenCV, and ROS 2 autonomy pipelines against the identical `/v1` API before deploying to real hardware.
