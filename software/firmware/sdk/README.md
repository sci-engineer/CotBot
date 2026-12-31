# CotBot Head Host SDK & Integrations (`firmware/sdk/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0

Transport-agnostic host libraries and ecosystem adapters talking to **any** CotBot Head (`mcu-mod` ESP32-P4, `ard-mod` Arduino UNO Q, or `--sim`) over **USB-NCM Ethernet (`10.42.0.2`)** or **Wi-Fi (`cotbot-head.local`)**.

| Folder | Purpose |
|---|---|
| [`python/`](python/) | Zero-dependency Python 3 REST + WebSocket SDK (`cotbot_head`) with OpenCV RTSP helper |
| [`mcp/`](mcp/) | LLM / Model Context Protocol (MCP) tool definitions & dispatcher (`cotbot_mcp_tools.py`) |
| [`ros2/`](ros2/) | ROS 2 Humble/Jazzy & Gazebo bridge node mapping `/v1` API + RTSP onto standard ROS 2 topics |

## Quick Example (Python + OpenCV)

```python
from cotbot_head import CotBotHeadClient

head = CotBotHeadClient("http://10.42.0.2:8080", token="your-16plus-char-device-token")
caps = head.capabilities()
imu_caps = head.imu_capabilities()
print("Variant:", caps["head_variant"], "| IMU:", imu_caps["model"], "| processing:", imu_caps["processing_source"])

head.display_face("happy", gaze_x=0.3)
head.set_motion_target(pan_deg=20.0, tilt_deg=8.0)
jpeg_bytes = head.capture_snapshot("cam0")
sensors = head.sensors_snapshot()
# Inspect whether IMU gave raw, hardware-processed, or both:
print("IMU has_raw:", sensors["imu"]["has_raw"], "has_processed:", sensors["imu"]["has_processed"])
```
