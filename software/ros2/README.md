# CotBot™ `v02.00` — ROS 2 (Jazzy / Humble), Gazebo Sim & MoveIt 2 Stack

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0

## 1. Three Strictly Validated `v02.00` Arduino UNO Q URDF + MoveIt 2 SRDF Models

All models follow **REP-103** (`+X` forward, `+Y` left, `+Z` up; SI `m / kg / rad`), carry analytical solid-primitive inertials, and pass `cad urdf validate` & `cad srdf validate --strict` *(the deferred low-cost ESP32-P4 Core-only URDF/SRDF lives separately in `cotbot-mcu-core/ros2/`)*:

| # | `robot:=` Model Name | Description | Movable DOF | Control YAML |
|---:|---|---|---:|---|
| **1** | **`cotbot_desktop_ard`** | Core Hybrid Desktop + `Arduino UNO Q` `5"` `72 mm` Stereo `96 mm` Head (`±135°` pan, `-60°..+35°` tilt) | **2** | `controllers_desktop.yaml` |
| **2** | **`cotbot_tabletop_am200_ard`** | Single-Plate `600 × 330 mm` Tabletop + `plinth_mobility` + Bolted `+210 mm` Towers + Dual `AM-ARM200` (`6+1` DOF ea) + `ard-mod` Stereo Head | **16** | `controllers_tabletop_am200.yaml` |
| **3** | **`cotbot_mobile_am200_ard`** | 3-Deck Diff-Drive Mobility Base (`Ø152 mm` wheels, `536 mm` track) + `TR12×2` Scissor Lift (`0..0.355 m`) + `plinth_mobility` + Elevated `+210 mm` Dual `AM-ARM200` + `ard-mod` Stereo Head | **19** | `controllers_mobile_am200.yaml` |

> **Upstream Arm Attribution:** The `AM-ARM200` (`6+1` DOF) arm kinematics and link geometry referenced by `cotbot_tabletop_am200_ard` and `cotbot_mobile_am200_ard` are based on the open-source **[`AM-ARM` (`AM-ARM200`) project by Li Yiteng (`liyiteng`)](https://github.com/liyiteng/AM-ARM)** (**Apache-2.0**).

## 2. Drivers & Standalone Examples

- **`drivers/cotbot_drivers/`:**
  - `head_driver_node.py` — Authenticated IP bridge to the `ard-mod` Arduino UNO Q head
  - `am200_dual_arm_driver_node.py` — `14`-joint Dual `AM-ARM200` (`6 × STS3095` + `8 × STS3215`) driver w/ CAD limit clamping
  - `mobile_base_scissor_driver_node.py` — Diff-Drive `/cmd_vel` + `/odom` + `/cotbot/scissor_lift/target_m` w/ mandatory height-aware velocity & deceleration interlocks
  - `kinematics.py` — Pure-Python CAD limits, encoder conversion & height-safety envelope math (zero `rclpy` dependency)
- **`examples/`:**
  - [`01_head_look_demo.py`](examples/01_head_look_demo.py) — Head pan/tilt sweep demo
  - [`02_am200_dual_arm_wave.py`](examples/02_am200_dual_arm_wave.py) — Coordinated `14`-joint Dual `AM-ARM200` wave demo
  - [`03_mobile_scissor_height_safe_drive.py`](examples/03_mobile_scissor_height_safe_drive.py) — Diff-drive + scissor lift bed→desk→kitchen height-safe workflow

## 3. Build, Validate & Launch

```bash
# Offline validation (URDF/SRDF XML, controller 1:1 joint checks, kinematics limits — no ROS needed!)
python3 tests/validate_ros2_workspace.py

# Build ROS 2 workspace (Ubuntu 24.04 Jazzy or 22.04 Humble)
python3 install_ros2.py --skip-apt
source build_ws/install/setup.bash

# Inspect any of the 3 UNO Q models in RViz2
ros2 launch cotbot_description display.launch.py robot:=cotbot_mobile_am200_ard

# Run real or mock hardware drivers
ros2 run cotbot_drivers am200_dual_arm_driver_node --ros-args -p mock_hardware:=true
ros2 run cotbot_drivers mobile_base_scissor_driver_node --ros-args -p mock_hardware:=true
```
