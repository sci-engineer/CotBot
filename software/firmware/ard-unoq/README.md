# CotBot `ard-mod` Firmware (`Arduino UNO Q`: `QRB2210` Linux + `STM32U585` RT-MCU)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0

Standalone dual-processor firmware for the **CotBot `ard-mod` Stereo V-SLAM Head** (`Arduino UNO Q` + Media Carrier `ASX00083` + Breakout Carrier `ASX00085` + `5.0"` Waveshare `5-DSI-TOUCH-A` + dual `IMX219` AF cameras + `FDCAN1`).

Implements the exact same CotBot Head Protocol v1 ([`../protocol/openapi.yaml`](../protocol/openapi.yaml)) as `mcu-esp32p4`.

## Sub-Projects

| Folder | Processor | Role |
|---|---|---|
| [`stm32-rt/`](stm32-rt/) | `STM32U585` (`160 MHz` Cortex-M33, Zephyr/Arduino) | Deterministic `200 Hz` `ST3215-HS` servo control (`USART1` via `TXS0102`), independent safety watchdog, `I2C4` (`BNO085`, `VL53L5CX`), `USART3` (`HLK-LD2420`), `SAI1` dual `INMP441`, `FDCAN1`, bridged to Linux via `arduino-router` (`LPUART1`) |
| [`linux-qrb2210/`](linux-qrb2210/) | `Qualcomm QRB2210` (Debian Linux + Adreno 702 GPU) | Unified `/v1` HTTP/REST + `/v1/ws` WebSocket daemon (`cotbot-head-daemon`), `configfs` USB-NCM Ethernet (`usb0` `10.42.0.2/24`), Avahi mDNS, `eMMC` asset storage, stereo `GStreamer` + `MediaMTX` RTSP/WebRTC, Wayland/DRM `5.0"` DSI display, and `PipeWire` AEC audio |

## Phase 1 Quick Start (Runs Immediately in `--sim` Mode on Any Linux PC or UNO Q!)

```bash
# Run Phase 1 daemon locally in simulation/mock mode (zero pip dependencies required!):
# Swap --imu-driver between bno085 (on-chip fused), icm42688-raw (raw-only), or mpu6050-sw (software fused)
PYTHONPATH=firmware/ard-unoq/linux-qrb2210:firmware/protocol \
  python3 -m cotbot_ard_head --host 127.0.0.1 --port 8080 --sim \
  --imu-driver bno085 --token cotbot-dev-admin-token-0001

# Query identity & capabilities (Bearer token required):
curl -s -H "Authorization: Bearer cotbot-dev-admin-token-0001" http://127.0.0.1:8080/v1/info | python3 -m json.tool
curl -s -H "Authorization: Bearer cotbot-dev-admin-token-0001" http://127.0.0.1:8080/v1/capabilities | python3 -m json.tool
```

## Arduino UNO Q Hardware Bring-Up

1. Enable Media Carrier + `5-DSI-TOUCH-A` on UNO Q Linux:
   ```bash
   sudo arduino-linux-config hw enable media-carrier display=5-dsi-touch-a
   sudo reboot
   ```
2. Flash [`stm32-rt/cotbot_stm32_rt.ino`](stm32-rt/cotbot_stm32_rt.ino) to the `STM32U585` via Arduino App Lab or `arduino-cli`.
3. Install USB-NCM gadget, Avahi mDNS service & `systemd` unit from [`linux-qrb2210/system/`](linux-qrb2210/system/).
