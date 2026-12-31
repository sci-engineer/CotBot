# CotBot Head Firmware & Host SDK Workspace (`firmware/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0

Unified IP-native streaming & HRI control firmware for **CotBot's** Phase 1 flagship **Arduino UNO Q (`ard-mod`)** dual-processor head over **USB-NCM Ethernet (`10.42.0.2`)** or **Wi-Fi (`cotbot-head.local`)**, plus the **Mobility & Scissor Lift** safety controller. *(The deferred low-cost ESP32-P4 Core-only firmware lives separately in `cotbot-mcu-core/firmware/mcu-esp32p4/`.)*

## Project Layout

| Path | Description |
|---|---|
| [`requirements.md`](requirements.md) | Authoritative Firmware & Host Interface Requirements Specification (SRS) |
| [`architecture.md`](architecture.md) | Dual-head system architecture, Mermaid diagrams, memory budgets & safety design |
| **[Build, Usage & Testing Guide](../README.md)** | Step-by-step instructions for local simulation, ESP-IDF / UNO Q flashing, token provisioning, host software & automated tests |
| [`protocol/`](protocol/) | Shared contract: [`openapi.yaml`](protocol/openapi.yaml), [`ws_messages.schema.json`](protocol/ws_messages.schema.json), [`audio_video_spec.md`](protocol/audio_video_spec.md), [`protocol_constants.h`](protocol/protocol_constants.h), [`protocol_constants.py`](protocol/protocol_constants.py) |
| [`ard-unoq/`](ard-unoq/README.md) | Standalone dual-processor project for `ard-mod` (`stm32-rt/` STM32U585 + `linux-qrb2210/` Debian daemon + USB-NCM/systemd/MediaMTX) |
| [`mobility-mcu/`](mobility-mcu/README.md) | Diff-Drive odometry + `TR12×2` Scissor Lift height-aware velocity-safety MCU controller |
| [`sdk/`](sdk/README.md) | Transport-agnostic Host Python SDK (`python/`), LLM/MCP tools (`mcp/`), and ROS 2 / Gazebo bridge (`ros2/`) |
| [`tests/`](tests/) | Automated Phase 1 verification suite (OpenAPI/JSON Schema, native C/C++ unit tests, live REST/WebSocket/MCP integration tests) |

## Run Phase 1 Verification Suite

```bash
python3 firmware/tests/run_phase1_tests.py
```
