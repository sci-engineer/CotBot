# CotBot Host Software Suite (`host-software/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0

Cross-platform (**Linux x86_64/ARM64, macOS, Windows**), **ROS 2-independent** host libraries, desktop GUI, browser Web Console, CLI test/OTA tools, and ROS 2 / OpenCV examples for controlling **CotBot `mcu-mod` (ESP32-P4)** and **`ard-mod` (Arduino UNO Q)** heads over **USB-NCM Ethernet (`10.42.0.2`)** or **Wi-Fi (`cotbot-head.local`)**.

Designed for **low CPU & memory footprint on embedded SBCs** (`Raspberry Pi 5`, `Arduino VENTUNO Q`, `NVIDIA Jetson Orin Nano / NX / AGX Orin`):
- **Zero mandatory pip dependencies** for core REST/WebSocket control, state management, file storage, WAV/CBA1 audio streaming, Browser Web Console, and CLI test tools.
- **Zero-backlog threaded OpenCV RTSP reader** (`VideoStreamReader`) with automatic hardware-decoder GStreamer pipeline selection (`nvv4l2decoder` on Jetson, `v4l2h264dec` on RPi 5 / ARM Linux, `CAP_FFMPEG` fallback everywhere) + seamless HTTP JPEG snapshot fallback when OpenCV or RTSP is not available.
- **Full Authentication & Hardware/IMU Abstraction:** Authenticates with per-device Bearer/API-Key tokens, identifies head variant (`mcu-mod` vs `ard-mod`) and dynamic hardware capabilities, and handles raw-only vs. hardware-fused vs. software-fused IMUs transparently.

> **Complete Developer Manual:** For full step-by-step firmware flashing (`ESP32-P4` & `Arduino UNO Q`), NVS/Linux token provisioning, SBC setup, ROS 2 usage, automated test suites, and troubleshooting, see **[`docs/common/firmware-and-software-guide.md`](../README.md)**.

---

## Layout

| Path | What It Provides |
|---|---|
| [`cotbot_host/session.py`](cotbot_host/session.py) | High-level `CotBotHead` API: connect, authenticate, auto-identify head & capabilities, background WebSocket telemetry/heartbeat, easy commands & file storage |
| [`cotbot_host/state.py`](cotbot_host/state.py) | Thread-safe `HeadState` store (identity, capabilities, IMU raw/processed, 8×8 ToF, radar, motion, display, health, event listeners) |
| [`cotbot_host/video.py`](cotbot_host/video.py) | Threaded latest-frame `VideoStreamReader` (OpenCV RTSP w/ SBC HW decode + HTTP JPEG fallback + stereo SBS splitter) |
| [`cotbot_host/audio.py`](cotbot_host/audio.py) | `AudioStreamIO` (`CBA1` binary WebSocket framing, WAV file chunk streamer/recorder, optional `sounddevice` live mic/speaker I/O) |
| [`cotbot_host/gui_app.py`](cotbot_host/gui_app.py) | Lightweight cross-platform Python Desktop GUI (`Tkinter` + `Pillow` + optional `OpenCV`) — camera view, pan/tilt controls, IMU + 8×8 ToF heatmap, display/audio/storage controls |
| [`cotbot_host/web_app.py`](cotbot_host/web_app.py) | Zero-dependency Browser Web Console (`cotbot-web`) — complete control, live MJPEG camera, live 8×8 ToF heatmap, IMU raw/processed toggle, mic recorder, storage & self-test in any browser |
| [`cotbot_host/cli.py`](cotbot_host/cli.py) | Small CLI diagnostic, test & OTA utilities (`cotbot-ctl`: `probe`, `test-all`, `monitor`, `sweep`, `snapshot`, `upload`, `display`, `audio-send`, `ota-update`) |
| [`cotbot_host/ota.py`](cotbot_host/ota.py) | Firmware update tools for `mcu-mod` (`idf.py` / `esptool` + SHA-256 package verifier) and `ard-mod` (`SSH/SCP` + `systemd` / `arduino-cli`) |
| [`examples/`](examples/) | Standalone pure-Python, OpenCV vision tracking, raw/fused IMU, media playback, **and ROS 2 Humble/Jazzy** examples |
| [`tests/run_host_tests.py`](tests/run_host_tests.py) | End-to-end automated test suite verifying library, video, audio, Web Console, CLI, GUI smoke & OTA |

---

## Quick Start

### 1. Run Against a Simulated Head (Zero Hardware Needed)
```bash
# Terminal 1: Start Phase 1 simulated ard-mod head
PYTHONPATH=firmware/ard-unoq/linux-qrb2210:firmware/protocol \
  python3 -m cotbot_ard_head --host 127.0.0.1 --port 8080 --sim --token cotbot-dev-admin-token-0001

# Terminal 2: Launch the Browser Web Console (open http://127.0.0.1:8090)
PYTHONPATH=host-software:firmware/sdk/python:firmware/protocol \
  python3 -m cotbot_host.web_app --head http://127.0.0.1:8080 --token cotbot-dev-admin-token-0001 --port 8090

# Or run the CLI self-test tool:
PYTHONPATH=host-software:firmware/sdk/python:firmware/protocol \
  python3 -m cotbot_host.cli --head http://127.0.0.1:8080 --token cotbot-dev-admin-token-0001 test-all

# Or launch the Desktop GUI (requires python3-tk + pillow):
PYTHONPATH=host-software:firmware/sdk/python:firmware/protocol \
  python3 -m cotbot_host.gui_app --head http://127.0.0.1:8080 --token cotbot-dev-admin-token-0001
```

### 2. Install Optional SBC / Desktop Extras
```bash
# Minimal (core library + Web Console + CLI tools — zero extra packages!)
pip install -e host-software/

# Full vision (OpenCV + NumPy + Pillow) + live mic/speaker audio (sounddevice):
pip install -e "host-software/[all]"
```

### 3. SBC Performance Tips (`RPi 5` / `Arduino VENTUNO Q` / `Jetson Orin`)
- **Prefer USB-NCM (`http://10.42.0.2:8080`)** over Wi-Fi when running on an onboard Plinth SBC (`Hub IN2`): `< 1 ms` latency and zero Wi-Fi packet loss.
- **`VideoStreamReader`** automatically drops stale frames in a background thread (`latest-frame` semantics) so OpenCV vision loops on ARM SBCs never accumulate latency, and selects `nvv4l2decoder` on Jetson or `v4l2h264dec` on RPi 5 when GStreamer OpenCV support is present.
- Use **`imu_mode="raw"`** for tightly-coupled V-SLAM (`ORB-SLAM3`/`VINS-Fusion`) and **`imu_mode="processed"`** or **`"both"`** for HRI / ROS 2 orientation.
