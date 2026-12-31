# CotBot — Unified Head Streaming & Control Firmware Architecture (`mcu-mod` & `ard-mod`)

Architectural blueprint for **CotBot's** two hot-swappable robot heads acting as **IP-native streaming & HRI appliances** over **Wi-Fi** or **USB Ethernet (CDC-NCM over the shared base USB 3.2 hub)**:

- **`mcu-mod` Head:** **ESP32-P4-NANO-WIFI6-DB** (`400 MHz` dual-core RISC-V + `ESP32-C5` Wi-Fi 6 + HW H.264/JPEG/PPA) + single `OV5647` AF camera + `4.3"` MIPI-DSI LCD (`800×480`; display HAL is resolution-agnostic so `4.5"` DSI panels drop in cleanly).
- **`ard-mod` Head:** **Arduino UNO Q** (`Qualcomm QRB2210` Debian Linux MPU + `STM32U585` Zephyr/Arduino RT-MCU) + Media & Breakout Carriers + **dual stereo `IMX219` AF cameras (`97 mm` baseline)** + `5.0"` MIPI-DSI LCD (`720×1280` rotated landscape `1280×720`) + `CAN-FD`.

---

## 1. Core Design Principle: One Unified IP Contract Across Both Heads & Transports

Whether the host (laptop, desktop PC, or optional Plinth SBC via Hub `IN2`) connects over **USB (as a USB Ethernet NIC)** or **Wi-Fi**, and whether CotBot wears the **`mcu-mod`** head or the **`ard-mod`** head, the host speaks **one identical IP-based protocol**.

```mermaid
flowchart LR
  subgraph HOST["Host PC / Plinth SBC / ROS 2 / Web UI"]
    SDK["CotBot Host SDK & ROS 2 Bridge"]
  end

  subgraph XPORT["Transport-Agnostic IP Layer"]
    USB["USB-NCM Ethernet Gadget (usb0: 10.42.0.2)"]
    WIFI["Wi-Fi 6 / STA / AP (wlan0: mDNS cotbot-head.local)"]
  end

  subgraph API["Unified Head Service Contract"]
    CTRL["REST + WebSocket (/v1/ws, /v1/*) - Control, Telemetry, LCD, Snapshots"]
    VID["RTSP / WebRTC (H.264) - cam0, cam1, stereo_sbs"]
    AUD["RTP / WS Audio (Opus / PCM16) - Full-Duplex Mic & Speaker"]
  end

  subgraph HEAD["Swappable CotBot Head"]
    MCU["mcu-mod: ESP32-P4 + ESP32-C5 (FreeRTOS / ESP-IDF)"]
    ARD["ard-mod: UNO Q QRB2210 Linux + STM32U585 RT-MCU"]
  end

  SDK <--> USB
  SDK <--> WIFI
  USB <--> CTRL
  USB <--> VID
  USB <--> AUD
  WIFI <--> CTRL
  WIFI <--> VID
  WIFI <--> AUD
  CTRL <--> MCU
  VID <--> MCU
  AUD <--> MCU
  CTRL <--> ARD
  VID <--> ARD
  AUD <--> ARD
```

### Why IP-Over-USB (USB-NCM) + Wi-Fi Beats Custom Serial/Bulk USB Protocols
1. **Zero Duplicate Transport Code:** Standard sockets (`HTTP/REST`, `WebSocket`, `RTSP/RTP`, `WebRTC`, `mDNS`) run identically over `usb0` and `wlan0`.
2. **Driverless Everywhere:** **USB CDC-NCM** (Network Control Model) has built-in inbox drivers on **Linux, macOS, and Windows 10/11** and aggregates Ethernet frames into USB High-Speed bulk transfers (`~150–250 Mbps` real-world over `480 Mbps` USB 2.0 HS — ample for dual 1080p H.264 + stereo audio + 100 Hz telemetry).
3. **Zero-Config Discovery & Seamless Failover:**
   - **`usb0` (Wired via Base USB 3.2 Hub):** Deterministic static IP `10.42.0.2/24` with a lightweight DHCP server on the head handing `10.42.0.10` to the host (`metric 100`, `< 1 ms` latency, zero RF jitter).
   - **`wlan0` (Untethered on Battery):** Standard STA or fallback SoftAP (`metric 200`), advertised via **mDNS (`_cotbot._tcp.local` / `cotbot-head.local`)**.
   - **Capability Discovery:** On connect, the host calls `GET /v1/capabilities` to adapt automatically to `1` vs `2` cameras, `800×480` vs `1280×720` LCD, stereo modes, and `CAN-FD` availability.

---

## 2. Hardware Capability Comparison (`mcu-mod` vs. `ard-mod`)

| Capability | `mcu-mod` (`ESP32-P4-NANO` + `ESP32-C5`) | `ard-mod` (`Arduino UNO Q`: `QRB2210` + `STM32U585`) |
|---|---|---|
| **Compute** | Dual-core `400 MHz` RISC-V (`32 MB` PSRAM) + `ESP32-C5` Wi-Fi 6 over SDIO | Quad-core `2.0 GHz` Cortex-A53 + Adreno 702 GPU (Debian Linux) + `160 MHz` Cortex-M33 (`STM32U585`, Zephyr/Arduino) |
| **USB Ethernet Port** | Native USB 2.0 HS OTG (`J2` via 5V-cut `adaptor_2`) → `TinyUSB CDC-NCM`; `H5` (`CH343P`) stays dedicated for flashing/logs | UNO Q `USB-C` (via 5V-cut `adaptor_1`) → Linux `configfs` composite USB Gadget (`ncm.usb0` + optional `ttyGS0` console) |
| **Cameras** | **1×** `OV5647` AF (`MIPI-CSI` `J3` + VCM on `I2C0`) | **2× Stereo** `IMX219` AF (`CSI0` left + `CSI1` right, `97 mm` baseline) |
| **H.264 Encoding** | On-chip **HW H.264 encoder** (`esp_h264`, up to `1080p@30`, optimal `720p@30`) | Qualcomm **V4L2 HW H.264 encoder** (`v4l2h264enc`, dual `1080p@30` or stitched `2560×720@30` stereo SBS) |
| **Still Snapshots** | On-chip **HW JPEG encoder** (live-tap at active res, or full `5 MP` `2592×1944` burst) | Hardware `v4l2jpegenc` via GStreamer `tee` (zero-stutter single or **frame-synced stereo pair** up to `8 MP` `3280×2464`) |
| **DSI Display** | `4.3"` DSI LCD (`800×480` RGB565 via `MIPI-DSI` `J1`, `LVGL 9` + HW `PPA` 2D) *(supports `4.5"` DSI via panel driver config)* | `5.0"` `5-DSI-TOUCH-A` (`720×1280` rotated landscape `1280×720` via `DSI0`, Wayland/DRM + Adreno 702 GPU) |
| **Audio** | `I2S1` dual `INMP441` (`72 mm` baseline) + `I2S0` `ES8311` + `NS4150B` (`8 Ω 2 W` speaker) + `ESP-SR` AEC | `STM32U585` `SAI1` dual `INMP441` (`84 mm` baseline) + Media Carrier `PM4125` `LINE OUT` → `PAM8403`/`LM4871` + `PipeWire`/`WebRTC APM` AEC |
| **Motion & Sensors** | `ESP32-P4` directly drives `ST3215-HS` (`UART` via `TXS0102`), `BNO085` + `VL53L5CX` (`I2C0`), `HLK-LD2420` (`UART`) | **`STM32U585`** owns `ST3215-HS` (`USART1`), `BNO085` + `VL53L5CX` (`I2C4` Qwiic), `HLK-LD2420` (`USART3`), `SAI1` mics, and `FDCAN1` (`D4/D5`) |

---

## 3. Security, Hardware Abstraction & Unified Protocol (`/v1`)

### 3.0 API Security & Authentication (Mandatory by Default)
- **Bearer / API-Key Authentication on All `/v1/*` Routes:** Every HTTP/REST request must supply `Authorization: Bearer <token>` (or `X-API-Key: <token>`), verified with constant-time comparison (`hmac.compare_digest` / XOR loop). Unauthenticated requests receive `401 Unauthorized` (`WWW-Authenticate: Bearer realm="cotbot-head"`).
- **WebSocket Authentication (`/v1/ws`, `/v1/audio/ws`, `/v1/can/ws`):** Validated during HTTP Upgrade via `Authorization: Bearer <token>` header or `?token=<token>` query parameter (for browser clients). Unauthorized upgrade requests are rejected with `401` before switching protocols.
- **Scoped Roles & Token Rotation:** Supports `viewer` (read-only info/capabilities/sensors/snapshots), `operator` (motion/display/audio/camera/storage/CAN), and `admin` (all endpoints + `POST /v1/auth/rotate` + `POST /v1/system/reboot`). Insufficient scope returns `403 Forbidden`.
- **Credential Provisioning:** Stored outside git — NVS partition on `ESP32-P4` (provisioned via `H5` USB-C serial console) and root-owned `/etc/cotbot/auth.json` or `COTBOT_API_TOKEN` on `Arduino UNO Q`. RTSP/WebRTC streams match device credentials when enabled over Wi-Fi.

### 3.0.1 Pluggable Hardware Abstraction Layer (HAL) & Raw/Processed IMU Contract
- **Swap Any Equivalent Hardware Without Changing the API:** Both firmware targets (`mcu-esp32p4` C vtable structs, `ard-unoq/stm32-rt` C++ interfaces, and `ard-unoq/linux-qrb2210` Python ABC drivers) decouple the `/v1` API from specific silicon (`ST3215-HS`, `OV5647`, `IMX219`, `BNO085`, `VL53L5CX`, `HLK-LD2420`, `INMP441`). Builders can plug in alternate servos, cameras, displays, rangefinders, or IMUs and report exact capabilities dynamically via `GET /v1/capabilities`.
- **Self-Describing Raw vs. Processed IMU Abstraction:**
  - Hardware-fused IMUs (e.g., `BNO085`, `BNO055`) report `processing_source: "imu_onchip"` and `data_modes_supported: ["raw", "processed", "both"]`.
  - Raw-only MEMS IMUs (e.g., `ICM-42688-P`, `MPU6050`, `BMI270`) report `processing_source: "none"` (or `"firmware_sw"` if optional Madgwick/Mahony software fusion is enabled) and `provides_processed.quaternion: false` when raw-only.
  - Every IMU payload contains explicit `data_mode`, `processing_source`, `has_raw`, `has_processed`, `raw` (`accel_m_s2`, `gyro_rad_s`, `mag_ut`, `temp_c`), and `processed` (`quat_xyzw`, `linear_accel_m_s2`, `gravity_m_s2`, `euler_deg`, `cal_accuracy`) fields — letting V-SLAM consume raw IMU data while HRI apps consume fused orientation with zero guesswork.

Every media/data stream uses the transport best suited for its latency and bandwidth profile instead of pushing H.264 frames over JSON:

| Plane | Protocol & Endpoint | Direction | Payload & Purpose |
|---|---|---|---|
| **Discovery & Config** | `HTTP/1.1` REST `:8080/v1/...` + `mDNS` | Bidirectional | `GET /v1/capabilities`, camera config (`res/fps/bitrate/af/stereo_mode`), still snapshots (`GET /v1/camera/{id}/snapshot`), LCD image/animation/text uploads, OTA & health |
| **Real-Time Control & Telemetry** | `WebSocket` `:8080/v1/ws` *(JSON + optional CBOR/MsgPack binary frames)* | Bidirectional | Pan/tilt setpoints & trajectories, torque/compliance mode, display state switches, heartbeat watchdog; streams `50–100 Hz` IMU + servo pose, `15 Hz` 8×8 ToF, radar presence, DOA azimuth, touch events |
| **Live H.264 Video** | `RTSP` `:8554/cam0` *(+ `/cam1`, `/stereo_sbs` on `ard-mod`)* · optional `WebRTC (WHEP)` | Head → Host | Low-latency Annex-B H.264 (`Baseline`/`Main`, configurable GOP/IDR-on-demand, `30–80 ms` glass-to-glass over `usb0`) |
| **Bidirectional Audio** | `RTP/UDP` (`:5004` mic / `:5006` spk) **or** `WS` `/v1/audio/ws` | Bidirectional | `Opus` (`20 ms` frames, `48 kHz` stereo mic / mono speaker) or raw `PCM16` (`16 kHz`) for zero-decode Python/ASR pipelines |
| **Fieldbus Bridge** *(opt. `ard-mod`)* | `WS` `/v1/can/ws` | Bidirectional | Transparent CAN-FD frame tunnel to Base / Plinth / Dual-Arm / Mobile Base (`J7`) |

### 3.1 Camera Control, Dynamic Resolution/FPS & Snapshots
- **Live Stream Configuration (`POST /v1/camera/config`):**
  ```json
  {
    "camera": "cam0",
    "mode": "single",
    "width": 1280,
    "height": 720,
    "fps": 30,
    "bitrate_kbps": 3000,
    "gop": 30,
    "autofocus": "continuous",
    "exposure": "auto"
  }
  ```
  - **Supported Presets (`mcu-mod`):** `640×480@30/60`, `1280×720@30` *(default sweet spot)*, `1920×1080@15–30`.
  - **Supported Modes (`ard-mod`):**
    - `dual_independent`: `/cam0` (Left) + `/cam1` (Right) as separate H.264 streams (e.g., `2 × 1280×720@30` or `2 × 640×480@60`).
    - `stereo_sbs`: Hardware-composited **frame-synchronized side-by-side** single H.264 stream (e.g., `2560×720@30` or `1280×480@30`) — eliminates cross-stream timestamp skew for stereo V-SLAM!
    - `single`: Only `cam0` active (lowest power/heat).
- **On-Demand Still Picture (`GET /v1/camera/{cam0|cam1|stereo}/snapshot?w=1920&h=1080&quality=90&af_trigger=true`):**
  - **Fast Tap (Same Resolution as Active Stream):** Grabs the next ISP YUV frame and runs the hardware JPEG encoder with **zero interruption** to the active H.264 stream.
  - **Full-Resolution Mode (`5 MP` on `OV5647`, `8 MP` on `IMX219`):**
    - On `ard-mod`, ISP dual-pad capture grabs high-res JPEG seamlessly; `camera=stereo` returns a synchronized left+right multipart/ZIP pair + `BNO085` IMU quaternion + calibration JSON.
    - On `mcu-mod`, if requested resolution exceeds the active stream's sensor mode, firmware briefly pauses the CSI pipeline (`~150–250 ms`), triggers VCM AF + HW JPEG capture, and automatically resumes H.264 with an immediate IDR keyframe.

### 3.2 Unified Display / LCD Engine (`4.3"`/`4.5"` & `5.0"` DSI)
Both heads expose the **same layered scene API** using normalized coordinates (`0.0–1.0`) + pixel sizing so host apps never hardcode `800×480` vs `1280×720`:

```mermaid
flowchart TD
  subgraph LAYERS["Unified LCD Compositor Stack (Bottom -> Top)"]
    L0["Layer 0 (Base Mode): face | image | animation | camera_preview | text"]
    L1["Layer 1 (Optional PiP / Subtitle Bar): Live text captions, QR code, ToF heatmap"]
    L2["Layer 2 (System HUD Overlay): USB/Wi-Fi icon, Battery %, Mic/AEC, Privacy Shutter alert"]
    L3["Touch Input Handler -> Emits tap/swipe events over /v1/ws"]
  end
  L0 --> L1 --> L2
```

| Display Mode | REST / WS API | Supported Formats & Behavior |
|---|---|---|
| **`face`** *(Default HRI)* | `POST /v1/display/face` | Procedural 60 FPS animated eyes (`neutral`, `happy`, `curious`, `listening`, `thinking`, `sleeping`, `alert`), direct pupil `(x, y)` saccade target for **eye-first gaze** ahead of neck motion, automatic blink & breathing |
| **`image`** | `POST /v1/display/image` *(multipart or URL/asset ID)* | `PNG`, `JPEG`, `WebP` (plus raw `RGB565` fast path on `mcu-mod`). Hardware-scaled (`PPA` on ESP32-P4 / GPU on QRB2210) with `fit: contain | cover | center` and optional `ttl_ms` auto-return |
| **`animation`** | `POST /v1/display/animation` + `/v1/display/assets` | Named cached assets playable by ID (`{"asset": "nod_sparkle", "loop": true}`): **Lottie JSON**, **GIF / APNG / sprite sheets** (both heads), plus **short H.264/MP4 clips** (`ard-mod` HW decode; MJPEG/RLE on `mcu-mod`) |
| **`camera_preview`** | `POST /v1/display/camera` | **Zero-copy local viewfinder** (`cam0`, `cam1`, `stereo_sbs`, or `last_snapshot`), optional `mirror: true` (selfie mode for HRI) and optional `tof_overlay: true` (8×8 depth grid overlay) |
| **`text`** | `POST /v1/display/text` | Full-screen message card **or** bottom subtitle ticker (`layer: "base" | "subtitle"`): title, body, font size, alignment, fg/bg colors, optional QR code, `ttl_ms` auto-dismiss |

---

## 4. Head Firmware Architecture A — `mcu-mod` (`ESP32-P4-NANO` + `ESP32-C5`)

Built on **ESP-IDF v5.5+ (FreeRTOS, C/C++)** with strict dual-core pinning and DMA zero-copy pipelines to keep `720p30`/`1080p30` H.264, `60 Hz` DSI LCD, full-duplex AEC audio, and `100 Hz` servo control deterministic without frame drops.

```mermaid
flowchart TD
  subgraph C0["Core 0: Control, Sensors & Networking (Deterministic RT)"]
    SERVO["Servo Task (100 Hz, Prio 9) - ST3215-HS 1 Mbps UART via TXS0102 + Watchdog"]
    SENS["Sensor Task (100 Hz, Prio 8) - I2C0 Bus Arbiter: BNO085, VL53L5CX, VCM, ES8311 + Radar UART"]
    NET["Network Stack (Prio 7) - TinyUSB CDC-NCM (J2) + ESP-Hosted Wi-Fi 6 (C5 SDIO) + lwIP"]
    SRV["Protocol Server (Prio 6) - HTTP/REST + WebSocket + RTSP/RTP + mDNS"]
  end

  subgraph C1["Core 1: Media Pipeline, Audio DSP & Display"]
    CSI["MIPI-CSI (OV5647) -> ISP -> HW PPA (Resize/Convert)"]
    H264["HW H.264 Encoder (esp_h264) -> NAL Ring Buffer"]
    JPEG["HW JPEG Encoder -> On-Demand Snapshot"]
    LCD["Display Engine (60 Hz, LVGL 9 + Direct Camera Layer) -> MIPI-DSI 4.3 in"]
    AUDIO["Audio Pipeline (I2S1 Dual INMP441 + I2S0 ES8311 + ESP-SR AEC + DOA + Opus)"]
  end

  CSI --> H264
  CSI --> JPEG
  CSI --> LCD
  H264 --> SRV
  JPEG --> SRV
  AUDIO <--> SRV
  SERVO <--> SRV
  SENS --> SRV
  SRV <--> LCD
  NET <--> SRV
```

### Key `mcu-mod` Engineering Details
- **Zero-Copy Hardware Fan-Out via `PPA` (2D Pixel-Processing Accelerator):**
  - `MIPI-CSI` captures raw Bayer from `OV5647` → hardware `ISP` outputs `YUV420`/`RGB565` into PSRAM framebuffers.
  - One frame feeds **HW `esp_h264`** directly for RTSP streaming, while **HW `PPA`** scales/crops/mirrors a copy to `800×480` RGB565 whenever `camera_preview` is active — keeping CPU load low!
- **Display Engine (`LVGL 9` + Direct Framebuffer Mode):**
  - Triple RGB565 framebuffers in `32 MB` PSRAM with hardware DSI tear-effect/VSYNC synchronization (`~2.3 MB` total).
  - `face`, `text`, `image`, and `Lottie/GIF` animations render in `LVGL 9` (with hardware `PPA` blit/fill acceleration). When `camera_preview` is active, `PPA` writes directly into the background canvas while `LVGL` draws only the lightweight transparent HUD/text overlay on top.
  - Small SPI/LittleFS flash partition (`4–8 MB`) stores cached user images, fonts, and boot/idle animations so the head looks alive immediately on power-up before any host connects.
- **I2C0 Bus Arbitration (`GPIO7/GPIO8`):**
  - Because `OV5647`/VCM, `VL53L5CX` (`0x29`), `BNO085` (`0x4A`), `ES8311` (`0x18`), and LCD touch share `I2C0` (`400 kHz`), **one dedicated I2C Manager / mutex owner** serializes transactions with prioritized slots (IMU & touch high priority, ToF `15 Hz`, VCM/codec on demand).
- **Audio Pipeline (`I2S1` + `I2S0`):**
  - `I2S1` (`GPIO20/21/22`) captures stereo `16 kHz` (or `48 kHz`) 24-bit PCM from the two chin `INMP441` mics; `I2S0` drives `ES8311` + `NS4150B` (`GPIO53 PA_CTRL`).
  - `ESP-SR` AEC subtracts the exact `I2S0` playback reference buffer before encoding to `Opus` (or raw `PCM16`) and computing 2-mic GCC-PHAT DOA (`72 mm` baseline).
- **USB & Wi-Fi Coexistence:**
  - `J2` (USB 2.0 HS OTG via `adaptor_2`) runs `esp_tinyusb` with `CONFIG_TINYUSB_NET_MODE_NCM=y` and generous NTB TX/RX buffers (`>= 16`) so `1080p` H.264 bursts never stall USB transmit.
  - `H5` (`CH343P` via `adaptor_1`) remains untouched for `idf.py flash` and serial crash logs (`CONFIG_ESP_CONSOLE_UART`).
  - `ESP32-C5` runs `ESP-Hosted-MCU` over SDIO for dual-band Wi-Fi 6 (`2.4/5 GHz`).
- **PSRAM Budget (`32 MB` Total on `ESP32-P4-NANO`):**
  - DSI triple framebuffers (`800×480×2×3`): `~2.3 MB`
  - CSI/ISP YUV capture ring (3 frames @ 1080p): `~9.3 MB` *(or `~4.1 MB` @ 720p)*
  - H.264 NAL + RTSP/lwIP socket buffers: `~2.5 MB`
  - LVGL + decoded user image/animation cache: `~8.0 MB`
  - Audio DMA + AEC + Opus buffers: `~1.0 MB`
  - **Headroom:** **`> 8 MB` free** even at `1080p`.

---

## 5. Head Firmware Architecture B — `ard-mod` (`Arduino UNO Q`: `QRB2210` + `STM32U585`)

`ard-mod` uses a **Split-Brain Real-Time / Linux Architecture** that leverages the UNO Q's dual processors cleanly: the **`STM32U585`** guarantees hard real-time motion, safety, IMU timing, stereo mic capture, and CAN-FD even if Linux is heavily loaded or rebooting, while the **`QRB2210` Linux MPU** owns dual-camera stereo H.264, GPU-accelerated `5.0"` DSI display, AEC audio, and networking.

```mermaid
flowchart TD
  subgraph LINUX["Qualcomm QRB2210 - Debian Linux (Media, Display, Network & Stereo Vision)"]
    NETQ["Network Manager: configfs USB-NCM (usb0) + Wi-Fi (wlan0) + Avahi mDNS"]
    APID["cotbot-head-daemon: Unified /v1 REST + WebSocket + Capability Broker"]
    GST["Stereo Vision Service (GStreamer + libcamera + V4L2 HW H.264/JPEG) -> MediaMTX RTSP/WebRTC"]
    DISPD["cotbot-displayd (Wayland / DRM-KMS + Adreno 702 GPU) -> 5 in DSI 1280x720"]
    AUDD["Audio Service (PipeWire + WebRTC APM AEC + Opus RTP/WS) -> PM4125 LINE OUT"]
    ROUTER["arduino-router (MessagePack RPC + Bulk Framed Bridge over ttyHS1)"]
  end

  subgraph STM32["STM32U585 - Zephyr / Arduino RT-MCU (Hard Real-Time Hardware Plane)"]
    RTCTRL["Servo & Safety Loop (200 Hz) - USART1 ST3215-HS via TXS0102 + Independent Watchdog"]
    RTSENS["Sensor Hub - I2C4 Qwiic (BNO085 200 Hz + VL53L5CX 15 Hz) + USART3 Radar"]
    RTMIC["Stereo Mic DMA - SAI1_Block_A (PE4/5/6 Dual INMP441) + Optional Local DOA"]
    RTCAN["CAN-FD Gateway - FDCAN1 (D4/D5) <-> Base / Plinth / Mobile Base J7"]
  end

  NETQ <--> APID
  NETQ <--> GST
  NETQ <--> AUDD
  APID <--> GST
  APID <--> DISPD
  APID <--> AUDD
  GST -- "DMABUF Zero-Copy Preview" --> DISPD
  APID <--> ROUTER
  AUDD <--> ROUTER
  ROUTER <== "Internal High-Speed UART (ttyHS1 <-> LPUART1)" ==> RTCTRL
  ROUTER <==> RTSENS
  ROUTER <==> RTMIC
  ROUTER <==> RTCAN
```

### 5.1 `STM32U585` Real-Time Firmware (`Zephyr / Arduino Core`)
- **Single Owner of All `3.3 V` Hardware Peripherals:**
  - `USART1` (`D0/D1` → `TXS0102`): `1 Mbps` half-duplex `ST3215-HS` bus (`ID 1` Pan, `ID 2` Tilt), S-curve trajectory interpolation, torque compliance / physical HRI nudge detection, and **autonomous safety watchdog** (holds/parks safely if Linux stops sending heartbeats for `> 500 ms`).
  - `I2C4` (`Qwiic` `PD13/PD12`): `BNO085` (`0x4A`) at `100–200 Hz` with microsecond timestamps + `VL53L5CX` (`0x29`) `8×8` depth grid at `15 Hz`.
  - `USART3` (`PD8/PD9` + `PE7`): `HLK-LD2420` 24 GHz presence radar (triggers instant wake events to Linux).
  - `SAI1_Block_A` (`PE4/PE5/PE6`): DMA capture of stereo `INMP441` mics (`16 kHz` or `48 kHz` 16/24-bit), framed in `10–20 ms` blocks with optional on-MCU GCC-PHAT DOA (`84 mm` baseline).
  - `FDCAN1` (`D4/D5`): Hardware CAN-FD (`1 Mbps` / `5 Mbps` data phase) bridging head ↔ base/plinth/dual-arm controllers.
- **Internal MCU ↔ Linux Bridge:**
  - Uses UNO Q's built-in **`arduino-router` (`Arduino_RPClite` MessagePack over `ttyHS1 ↔ LPUART1`)** for low-rate RPC commands (`set_pose`, `set_torque`, `get_status`, `can_tx`) and **COBS-framed binary packets** for continuous high-rate streams (`BNO085` IMU + stereo `INMP441` PCM frames at `2–3 Mbps` baud) to keep serialization overhead negligible.

### 5.2 `Qualcomm QRB2210` Debian Linux Stack (`systemd` Services)
1. **Stereo Vision & Video Service (`GStreamer` + `MediaMTX`):**
   - Captures `CSI0` (Left `IMX219`) and `CSI1` (Right `IMX219`) via `libcamerasrc` / `v4l2src`.
   - Uses hardware **V4L2 H.264 (`v4l2h264enc`)** and **JPEG (`v4l2jpegenc`)** encoders via a GStreamer `tee` pipeline:
     - Branch 1 → `MediaMTX` local RTSP/WebRTC server publishing `/cam0`, `/cam1`, and hardware-stitched `/stereo_sbs` (with both **RTSP** and browser-native **WebRTC WHEP**!).
     - Branch 2 → Zero-stutter on-demand JPEG snapshots (single or synchronized stereo pair).
     - Branch 3 → Zero-copy `DMABUF` feed into `cotbot-displayd` when LCD `camera_preview` is enabled.
   - Reconfiguring resolution/FPS/bitrate dynamically tears down and rebuilds only the GStreamer pipeline branch (`< 200 ms`) while keeping WebSocket control, audio, and LCD untouched.
2. **Display Compositor (`cotbot-displayd` on `5-DSI-TOUCH-A` `1280×720` Landscape):**
   - Lightweight GPU-accelerated compositor (Wayland/DRM-KMS using **SDL2 / Skia / Qt Quick / Cairo + OpenGL ES** on Adreno 702 — no heavy browser needed!).
   - Native support for 60 FPS vector HRI eyes, `PNG/JPEG/WebP` images, `Lottie/GIF/APNG/MP4` animations, zero-copy live single or stereo camera preview, rich UTF-8 text/subtitles/QR cards, transparent HUD overlay, and `libinput` capacitive multi-touch events forwarded to `/v1/ws`.
3. **Full-Duplex Audio Service (`PipeWire` + `WebRTC APM`):**
   - Exposes the `STM32U585` stereo `INMP441` bridge stream as a virtual PipeWire/ALSA capture device.
   - Routes host TTS/audio playback to the Media Carrier `PM4125 LINE OUT` (`PAM8403`/`LM4871` top-of-head speaker) through PipeWire's `WebRTC` echo-canceller (`module-echo-cancel`) so barge-in works cleanly, and streams bidirectional `Opus`/`PCM16` over RTP or `/v1/audio/ws`.
4. **USB Ethernet Gadget & Wi-Fi (`systemd-networkd`):**
   - Boot-time `configfs` script creates a USB composite gadget (`ncm.usb0` + `acm.GS0`) on the UNO Q USB-C OTG controller, assigns `10.42.0.2/24` with `dnsmasq` DHCP, and runs alongside `wlan0` + `avahi-daemon` (`cotbot-head.local`).

---

## 6. Control Loop, Watchdog & Safety Sequence

Both heads enforce **identical mechanical & HRI safety invariants** locally so a crashed host script or dropped Wi-Fi link can never slam the neck into hard stops:

```mermaid
sequenceDiagram
  participant Host as Host / ROS 2
  participant Head as Head Control Loop (ESP32-P4 / STM32U585)
  participant Servo as ST3215-HS (ID 1 Pan, ID 2 Tilt)

  Note over Head,Servo: Boot: Read 12-bit absolute encoder (< 360 deg travel) - Zero homing sweep!
  Head->>Servo: Read Present Position (ID 1, ID 2)
  Servo-->>Head: Current Pan/Tilt angles
  Host->>Head: WS connect + GET /v1/capabilities
  Head-->>Host: head_type, cameras, lcd_res, servo_limits
  loop Every 10-20 ms (50-100 Hz)
    Host->>Head: move_head(pan, tilt, max_vel, acc) + gaze(eye_x, eye_y)
    Note over Head: Clamp strictly to +-168 deg pan / -60..+35 deg tilt + Eye-first saccade (< 80 ms)
    Head->>Servo: Sync Write Goal Pos/Vel/Acc
    Servo-->>Head: Pos, Load, Temp, Voltage
    Head-->>Host: Telemetry (pose, IMU quat, ToF 8x8, radar, DOA, load)
  end
  Note over Host,Head: If host heartbeat lost > 500 ms -> Smooth decel & hold (or soft park)
```

### Mandatory Local Safety Invariants
1. **Zero-Sweep Boot:** Read `ST3215-HS` `ID 1` (`1:1`, `340°` span) and `ID 2` (`2.222:1` `40T:18T` rodless straight spur, `224.4°` span) absolute positions at startup — never blindly command center without reading current pose.
2. **Hard Software Bounds:** Enforce `pan ∈ [-168°, +168°]` (inside `±170.2°` V-groove physical stop) and `tilt ∈ [-60°, +35°]` (`-60°` DOWN to `+35°` UP, inside `-63°..+38°` physical stop) inside the lowest-level servo driver.
3. **Physical HRI Compliance:** Monitor `Present Load` + position error; in `compliant` mode, automatically yield or drop torque if a user gently holds or nudges the head.
4. **Watchdog & Thermal Guard:** Smooth deceleration + hold if host heartbeats time out (`> 500 ms`), and torque throttle/warning if servo temperature exceeds `65 °C` or `LTC3780` rail drops below `10.5 V`.

---

## 7. Recommended Repository Layout (`firmware/`)

```text
firmware/
├── architecture.md               # This document (system & protocol architecture)
├── protocol/                     # Single source of truth shared by both heads & host SDK
│   ├── openapi.yaml              # /v1 REST API (capabilities, camera, snapshot, display)
│   ├── ws_messages.schema.json   # /v1/ws JSON/CBOR control & telemetry schemas
│   └── audio_video_spec.md       # RTSP URLs, RTP payload types, Opus/PCM framing
├── sdk/                          # Transport-agnostic Host SDK (works identically on mcu-mod & ard-mod)
│   ├── python/cotbot_head/       # Async Python client (video, audio, sensors, pan/tilt, LCD)
│   └── ros2/cotbot_head_bridge/  # ROS 2 Humble/Jazzy node (Image, CameraInfo, Imu, JointState)
├── mcu-esp32p4/                  # mcu-mod ESP-IDF v5.5+ project (ESP32-P4-NANO + ESP32-C5)
│   ├── main/
│   ├── components/
│   │   ├── net_usb_wifi/         # TinyUSB CDC-NCM + ESP-Hosted Wi-Fi 6 + mDNS + DHCP
│   │   ├── media_video/          # MIPI-CSI OV5647 + ISP + PPA + esp_h264 + HW JPEG + RTSP
│   │   ├── media_audio/          # I2S1 INMP441 + I2S0 ES8311 + ESP-SR AEC + DOA + Opus
│   │   ├── display_engine/       # MIPI-DSI + LVGL 9 + face/image/anim/camera/text + touch
│   │   ├── motion_sensors/       # ST3215-HS UART + I2C0 arbiter (BNO085, VL53L5CX) + Radar
│   │   └── api_server/           # /v1 REST + WebSocket + watchdog
│   └── sdkconfig.defaults
└── ard-unoq/                     # ard-mod dual-processor firmware (Arduino UNO Q)
    ├── stm32-rt/                 # STM32U585 Zephyr/Arduino real-time sketch
    │   ├── servo_st3215.*        # USART1 1 Mbps bus + trajectory + safety watchdog
    │   ├── sensors_i2c_uart.*    # I2C4 (BNO085, VL53L5CX) + USART3 (HLK-LD2420)
    │   ├── audio_sai1.*          # SAI1 stereo INMP441 DMA capture + optional DOA
    │   ├── canfd_gateway.*       # FDCAN1 bridge to Base / Plinth / Mobile Base J7
    │   └── bridge_link.*         # arduino-router RPC + high-rate framed telemetry/audio
    └── linux-qrb2210/            # Qualcomm QRB2210 Debian services
        ├── system/               # configfs USB-NCM gadget, systemd units, avahi service
        ├── vision_service/       # GStreamer stereo/single H.264 + HW JPEG + MediaMTX config
        ├── display_service/      # Wayland/DRM GPU compositor (face/image/anim/camera/text)
        ├── audio_service/        # PipeWire virtual mic + WebRTC APM AEC + Opus RTP/WS
        └── head_daemon/          # Unified /v1 REST + WebSocket API + STM32 bridge client
```

---

## 8. Recommended Phased Bring-Up Order

1. **Phase 1 — Transport & Shared Protocol:** Bring up USB-NCM (`10.42.0.2`) + Wi-Fi + mDNS (`cotbot-head.local`) + `GET /v1/capabilities` + `/v1/ws` heartbeat on both heads.
2. **Phase 2 — Motion, Sensors & Safety:** Implement `ST3215-HS` zero-sweep absolute readout, `±168°` pan / `-60°..+35°` tilt clamps, `BNO085`, `VL53L5CX`, `HLK-LD2420`, and `500 ms` disconnect watchdog (and `FDCAN1` on `ard-mod`).
3. **Phase 3 — H.264 Video & Snapshots:** Bring up `OV5647` HW H.264 + RTSP + HW JPEG snapshot on `mcu-mod`, and synchronized stereo `IMX219` GStreamer + `MediaMTX` (`cam0`/`cam1`/`stereo_sbs`) + stereo snapshots on `ard-mod`.
4. **Phase 4 — Layered DSI Display Engine:** Implement `face` (eye-first saccades), `text`, `image`, `animation`, and zero-copy `camera_preview` + touch feedback on `4.3"` (`800×480`) and `5.0"` (`1280×720`) DSI displays.
5. **Phase 5 — Full-Duplex AEC Audio & DOA:** Bring up stereo `INMP441` capture + speaker playback + AEC (`ESP-SR` / `PipeWire WebRTC APM`) + 2-mic GCC-PHAT DOA over RTP/Opus.
6. **Phase 6 — Host Python SDK & ROS 2 Bridge:** Wrap the unified `/v1` API once so any host application or ROS 2 stack hot-swaps seamlessly between `mcu-mod` and `ard-mod` over USB or Wi-Fi.
