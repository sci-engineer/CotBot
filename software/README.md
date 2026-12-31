# CotBot™ `v02.00` — Software Stack (`software/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder)  
Software License: **Apache License 2.0** (Permissive Open Source with Attribution — see [`../LICENSE`](../LICENSE)).

---

## Architecture Overview (`v02.00` Quiet-Base + Flagship UNO Q Stack)

Every software layer in **CotBot™ `v02.00`** runs cleanly in **zero-hardware simulation mode** out of the box and talks to real hardware over standard IP/USB/CAN interfaces with **zero vendor lock-in**:

- **Head Compute (`Arduino UNO Q` + Media Carrier ONLY):** `QRB2210` Debian Linux daemon + `STM32U585` RT MCU driving the `5"` DSI LCD, symmetric `72 mm` stereo `IMX219` cameras, centered `VL53L5CX` ToF, floor `BNO085/BNO086` IMU, dual quiet `4010/4020` PWM fans, `CAN-FD`, and direct analog speaker line-out.
- **Quiet Base Real-Time Controller (`Waveshare ESP32-P4-Core-DEV-KIT` + `74AHCT126`):** Deterministic 3-bus Feetech/Waveshare serial bus servo control (Neck pan/tilt + Left/Right `AM-ARM200` arms), stereo `INMP441` I2S microphones (`112 mm` baseline), optional `HLK-LD2420` radar, and `I2C` `EMC2101` fan telemetry (`plinth_dcdc`).
- **Mobility & Scissor Lift Safety Controller (`mobility-mcu`):** C++17 `STM32`/`ESP32` controller implementing Compliant Rocker Diff-Drive odometry, hardware `E-Stop` interlocks, and height-aware Nav2 velocity/deceleration limits (`bed` / `desk` / `kitchen` / `high_shelf`).

```text
software/
├── README.md                  # This overview
├── firmware/
│   ├── protocol/              # Authoritative OpenAPI + WebSocket JSON schemas & audio/video spec
│   ├── ard-unoq/              # Arduino UNO Q dual-processor firmware (STM32U585 RT + QRB2210 Debian daemon)
│   ├── mobility-mcu/          # STM32 / ESP32 Diff-Drive odometry + TR12x2 Scissor Lift height-safety MCU firmware
│   ├── sdk/                   # Transport-agnostic Python SDK, LLM/MCP tool server & ROS 2 head bridge
│   └── tests/                 # Automated Phase 1 + mobility safety verification tests
├── host-libraries/            # Cross-platform (Linux/macOS/Windows) ROS-independent Python suite:
│   ├── cotbot_host/           #   CotBotHead session, video/audio, CLI, Web Console, Desktop GUI, OTA & AM200/Mobility client
│   ├── examples/              #   7 runnable examples (no-ROS quickstart, OpenCV, IMU, audio, ROS 2, AM-ARM200 & scissor lift)
│   └── tests/                 #   End-to-end automated host test suite
└── ros2/                      # Complete ROS 2 (Jazzy / Humble) + Gazebo Sim + MoveIt 2 workspace:
    ├── cotbot_description/    #   Validated CAD-exact UNO Q URDF + MoveIt 2 SRDF models (desktop, tabletop AM200, mobile AM200)
    ├── cotbot_gazebo/         #   Gazebo Sim lab world, ros_gz_bridge & 1:1 ros2_control YAMLs
    ├── cotbot_drivers/        #   Hardware & mock drivers: head, Dual AM-ARM200 (14x Feetech), Diff-Drive + Scissor Lift
    ├── cotbot_software/       #   HRI behavior, teleop manager, bimanual demo & master bring-up launch
    ├── examples/              #   Standalone runnable ROS 2 Python demo scripts
    └── tests/                 #   Offline URDF/SRDF, kinematics & YAML consistency validator
```

---

## Quick Verification (Runs Offline on Any Linux/macOS/Windows Machine)

```bash
# 1. Firmware protocol, C/C++ unit tests & simulated head integration tests
python3 software/firmware/tests/run_phase1_tests.py
g++ -std=c++17 -O2 -Wall -Werror \
  software/firmware/mobility-mcu/mobility_safety_controller.cpp \
  software/firmware/mobility-mcu/test_mobility_safety.cpp \
  -o /tmp/test_mobility_safety && /tmp/test_mobility_safety

# 2. Cross-platform Host Libraries + AM-ARM200 / Mobility & Scissor Demo (zero hardware)
python3 software/host-libraries/tests/run_host_tests.py
PYTHONPATH=software/host-libraries python3 software/host-libraries/examples/07_am200_and_mobile_scissor_demo.py --sim

# 3. ROS 2 Workspace & URDF/SRDF Validation
python3 software/ros2/tests/validate_ros2_workspace.py
```
