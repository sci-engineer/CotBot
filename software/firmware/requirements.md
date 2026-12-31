# CotBot — Head Firmware & Host Interface Requirements Specification (SRS)

**Document Version:** `1.0.0` · **Protocol Version:** `v1` (`1.0.0`)
**Applies To:** `firmware/protocol/`, `firmware/mcu-esp32p4/`, `firmware/ard-unoq/` (`stm32-rt` + `linux-qrb2210`), `firmware/sdk/`

---

## 1. Purpose & System Scope

CotBot's head operates as an **IP-native, transport-agnostic streaming & HRI appliance** over either **Wi-Fi** or **USB Ethernet (CDC-NCM over the base USB 3.2 hub)**. Two swappable head variants share one identical host protocol contract:

| Target Project Folder | Head Hardware | Key Differentiators |
|---|---|---|
| `firmware/mcu-esp32p4/` | `ESP32-P4-NANO-WIFI6-DB` (`ESP32-P4` + `ESP32-C5`) | Single `OV5647` VCM AF camera (`CSI`), `4.3"` DSI LCD (`800×480`; panel-agnostic for `4.5"` DSI), `ES8311`/`NS4150B` speaker, dual `INMP441` (`I2S1`), `LittleFS` + optional `MicroSD` (`SD1`), `TinyUSB CDC-NCM` (`J2`) + `ESP-Hosted` Wi-Fi 6 |
| `firmware/ard-unoq/stm32-rt/` | `Arduino UNO Q` — `STM32U585` RT-MCU | Hard real-time owner of `USART1` `ST3215-HS` servos + independent safety watchdog, `I2C4` (`BNO085`, `VL53L5CX`), `USART3` (`HLK-LD2420`), `SAI1` dual `INMP441`, `FDCAN1` (`D4/D5`), bridged over `LPUART1` (`arduino-router`) |
| `firmware/ard-unoq/linux-qrb2210/` | `Arduino UNO Q` — `Qualcomm QRB2210` Debian MPU | **Dual stereo `IMX219` AF cameras** (`CSI0`/`CSI1`, `97 mm` baseline), `5.0"` DSI LCD (`5-DSI-TOUCH-A`, `1280×720` landscape), `PM4125 LINE OUT` speaker + `PipeWire` AEC, `eMMC` storage, Linux `configfs` USB-NCM (`usb0`) + Wi-Fi (`wlan0`) |
| `firmware/protocol/` | Shared Contract | OpenAPI `3.1` (`openapi.yaml`), WebSocket JSON Schema (`ws_messages.schema.json`), media framing spec (`audio_video_spec.md`), and synced C/Python constants (`protocol_constants.{h,py}`) |
| `firmware/sdk/` | Host Clients & Integrations | Python SDK (`python/cotbot_head/`), ROS 2 / Gazebo bridge (`ros2/`), OpenCV & LLM/MCP tool server adapters (`mcp/`) |

---

## 2. Functional Requirements

### 2.1 Discovery, Security, Identity, Versioning & Capabilities (`FR-CAP`, `FR-SEC`)
- **`FR-SEC-01` Mandatory API Authentication:** All `/v1/*` HTTP/REST and WebSocket (`/v1/ws`, `/v1/audio/ws`, `/v1/can/ws`) endpoints shall require authentication by default using a provisioned per-device Bearer token (`Authorization: Bearer <token>` or `X-API-Key: <token>`; WebSockets also accept `?token=<token>` for browser clients). Constant-time token verification shall be used in both C and Python. Unauthenticated or invalid requests shall return HTTP `401 Unauthorized` (`WWW-Authenticate: Bearer realm="cotbot-head"`).
- **`FR-SEC-02` Role Scopes & Key Rotation:** Support scoped credentials (`viewer`: read-only info/capabilities/health/sensors/snapshots; `operator`: motion/display/audio/camera/storage/CAN; `admin`: full access + `POST /v1/auth/rotate` + `POST /v1/system/reboot`). Insufficient scope shall return HTTP `403 Forbidden`. Tokens shall be stored in NVS (`mcu-mod`) or root-protected `/etc/cotbot/auth.json` / `COTBOT_API_TOKEN` env (`ard-mod`) — never hardcoded in source control.
- **`FR-SEC-03` Media Stream & Transport Protection:** RTSP/WebRTC endpoints shall advertise `auth.rtsp_auth_required` in `/v1/capabilities` and enforce credentials when exposed over Wi-Fi; TLS (`HTTPS`/`WSS`) or WPA3/VPN is recommended on untrusted networks.
- **`FR-CAP-01` Identity & Versions (`GET /v1/info`):** Every authenticated client can query `device_id`, `head_variant` (`mcu-mod` | `ard-mod` | `sim`), `firmware_version` (SemVer), `protocol_version` (`1.0.0`), `hardware_revision`, `board_model`, `mcu_model`, `mpu_model` (if any), `uptime_ms`, active network interfaces (`usb0`, `wlan0`, IPs, RSSI), and build metadata.
- **`FR-CAP-02` Hardware-Abstracted Dynamic Capability Query (`GET /v1/capabilities`):** Every head shall expose driver-abstracted, machine-readable capabilities so hosts adapt cleanly to substituted hardware with equivalent capabilities:
  - Camera drivers (`id`, `driver`, `sensor`, `interface` [`mipi_csi`|`uvc_usb`|`sim`], max resolution, H.264 presets, autofocus, stereo baseline/RTSP/WebRTC URLs).
  - Display driver (`driver`, `panel_model`, `interface`, `width`, `height`, `diagonal_inch`, `touch`, supported modes & animation formats).
  - Audio driver (`driver`, `mic_model`, `speaker_model`, `mic_channels`, `mic_baseline_mm`, `sample_rates`, `codecs`, `aec`, `doa`).
  - Actuator/Motion driver (`driver`, `model`, `axes`, gear ratios, soft limits, compliance & choreography support).
  - Sensor drivers — **explicitly exposing IMU `data_modes_supported` (`raw`, `processed`, `both`), `processing_source` (`imu_onchip` | `firmware_sw` | `none`), `provides_raw` (`accel`/`gyro`/`mag`/`temp`), and `provides_processed` (`quaternion`/`linear_accel`/`gravity`/`euler_deg`)**, plus abstracted range (`ToF`/Lidar), presence (`radar`/PIR), touchscreen, and fieldbus (`can_fd`).
  - Storage descriptor (`available`, `backend`, `total_bytes`, `free_bytes`, `max_file_bytes`, namespaces).
  - Security descriptor (`auth_required`, `schemes`, `roles_supported`, `rtsp_auth_required`).
- **`FR-CAP-03` Health & Diagnostics (`GET /v1/health`):** Report live subsystem readiness (`ok` | `degraded` | `fault` | `not_present`), CPU/PSRAM/disk utilization, servo bus voltage/temperature, I2C bus scan results, and watchdog state.
- **`FR-CAP-04` Zero-Config Discovery:** Advertise `_cotbot._tcp.local` via mDNS (`cotbot-head.local`) on both `usb0` (`10.42.0.2/24` with head DHCP server) and `wlan0`.

### 2.2 Storage & On-Head Asset Management (`FR-STOR`)
- **`FR-STOR-01` Graceful Storage Availability:** If writable storage is present (`LittleFS`/MicroSD on `mcu-mod`; `/var/lib/cotbot/storage` eMMC on `ard-mod`), expose full CRUD APIs; if unavailable/read-only, report `storage.available = false` in `/v1/capabilities` and return HTTP `503` with structured error code `STORAGE_UNAVAILABLE`.
- **`FR-STOR-02` Namespaced Asset CRUD (`/v1/storage/{namespace}`):** Support `images`, `animations`, `audio`, `motions`, and `calibration` namespaces:
  - `GET /v1/storage` — storage capacity, free bytes, mount backend.
  - `GET /v1/storage/{namespace}` — list files (`name`, `size_bytes`, `sha256`, `mime_type`, `updated_at`).
  - `PUT /v1/storage/{namespace}/{name}` — upload/overwrite asset (streaming body or raw binary) with strict path-traversal rejection and size/quota checks.
  - `GET /v1/storage/{namespace}/{name}` — download stored asset (e.g., calibration JSON or captured clips).
  - `DELETE /v1/storage/{namespace}/{name}` — remove stored asset.

### 2.3 Video Streaming & On-Demand Snapshots (`FR-VID`)
- **`FR-VID-01` H.264 Hardware Streaming:** Stream Annex-B H.264 over RTSP (`:8554/cam0`; plus `/cam1` and frame-synced `/stereo_sbs` on `ard-mod`) with optional WebRTC (`WHEP` on `ard-mod`, optional `esp_webrtc` on `mcu-mod`), directly consumable by **OpenCV (`cv2.VideoCapture`)**, **FFmpeg**, **GStreamer**, and **ROS 2**.
- **`FR-VID-02` Dynamic Resolution, FPS, Bitrate & Optics (`POST /v1/camera/config`):** Allow host to switch resolution, FPS, bitrate, GOP/keyframe request (`POST /v1/camera/{id}/keyframe`), stereo mode (`single` | `dual_independent` | `stereo_sbs`), VCM autofocus mode/position, and exposure/white balance at runtime.
- **`FR-VID-03` On-Demand Still Pictures (`GET /v1/camera/{id}/snapshot`):** Capture hardware JPEG stills at active or requested resolution (including **synchronized stereo pair** left+right + IMU pose metadata on `ard-mod` for V-SLAM & VLM/LLM tool calls), with optional save-to-storage (`save_as`).

### 2.4 Full-Duplex Audio Streaming, Playback & DSP (`FR-AUD`)
- **`FR-AUD-01` Mic Capture & Streaming:** Stream stereo `INMP441` audio (`16/48 kHz`, `Opus` or raw `PCM16`) over RTP/UDP or `/v1/audio/ws` for PC-side ASR, VAD, wake-word, or LLM voice pipelines.
- **`FR-AUD-02` Live Speaker Stream & Stored Clip Playback:** Support both real-time host→head audio streaming (TTS output to head speaker) AND playing stored clips (`POST /v1/audio/play` with `asset: "chime.wav"`, `volume`, `loop`) plus `POST /v1/audio/stop` and `POST /v1/audio/config` (volume, mute, AEC enable).
- **`FR-AUD-03` On-Head AEC & DOA:** Run local Acoustic Echo Cancellation using the speaker reference and publish 2-mic GCC-PHAT Direction-of-Arrival (`doa_azimuth_deg`, `vad_active`, `rms_dbfs`) in telemetry.

### 2.5 Pan-Tilt Motion Control & Choreography Playback (`FR-MOT`)
- **`FR-MOT-01` Direct Position / Velocity / Gaze Control:** Command `pan_deg`, `tilt_deg`, `max_vel_deg_s`, `acc_deg_s2`, and optional synchronized eye-first `gaze_xy` over `/v1/ws` or `POST /v1/motion/target`.
- **`FR-MOT-02` Compliance & Kinesthetic Teaching:** Support `POST /v1/motion/mode` (`active` | `compliant` | `torque_off` | `park`), exposing live joint position, velocity, load, temperature, and voltage at `50–100 Hz` for ROS 2 `JointState` and kinesthetic recording.
- **`FR-MOT-03` Stored & Streaming Motion Choreography Playback (`POST /v1/motion/play`):** Execute stored or inline keyframe motion tracks (`motions/*.json` — e.g., `nod`, `head_shake`, `curious_tilt`) containing timed `(t_ms, pan_deg, tilt_deg, face_expr, eye_xy, audio_asset)` keyframes so complex HRI gestures play smoothly on-head with zero network jitter!
- **`FR-MOT-04` Local Safety & Zero-Sweep Boot:** Read `ST3215-HS` absolute encoders (`ID 1` `1:1` `< 360°`, `ID 2` `2.222:1` `40T:18T` `< 360°`) at boot; enforce hard firmware clamps `pan ∈ [-168°, +168°]`, `tilt ∈ [-60°, +35°]`; smoothly decelerate and hold if host heartbeat times out (`> 500 ms` configurable).

### 2.6 Display / LCD Content & Interactive Touch (`FR-DISP`)
- **`FR-DISP-01` Multi-Mode Layered Display API (`/v1/display/*`):** Support `face` (procedural 60 FPS eyes/emotions + pupil saccades), `image` (inline upload or stored `images/*` PNG/JPEG/WebP), `animation` (stored or uploaded Lottie/GIF/APNG/sprite/MP4), `camera_preview` (zero-copy live `cam0`/`cam1`/`stereo_sbs` or last captured photo, with optional mirror & ToF depth overlay), and `text` (title/body/subtitle ticker/QR code with `ttl_ms`).
- **`FR-DISP-02` Persistent HUD & Backlight Control:** Support toggling the top HUD overlay (`USB`/`Wi-Fi`, battery, mute, privacy shutter warning), screen brightness (`0–100%`), and sleep/wake (`POST /v1/display/power`).
- **`FR-DISP-03` Capacitive Touch Events:** Emit normalized `(x, y)` `tap`, `double_tap`, `long_press`, and `swipe` events over `/v1/ws`.

### 2.7 Hardware Abstraction, Head Sensors & Raw/Processed IMU (`FR-HAL`, `FR-SENS`)
- **`FR-HAL-01` Pluggable Driver Interfaces:** Every hardware subsystem (actuators, IMU, range/ToF, presence/radar, camera, display, audio, fieldbus, storage) shall sit behind a clean driver interface (`vtable` structs in C / abstract classes in C++ and Python) so builders can substitute alternate sensors, servos, displays, or cameras with similar capabilities without changing API routes or host SDK code.
- **`FR-SENS-01` Abstract Raw vs. Processed IMU Contract:**
  - Any IMU driver shall declare in `/v1/capabilities` whether it provides **raw** inertial readings (`accel_m_s2`, `gyro_rad_s`, optional `mag_ut`, `temp_c`), **processed/fused** orientation data (`quat_xyzw`, `linear_accel_m_s2`, `gravity_m_s2`, `euler_deg`, `cal_accuracy`), or **both**, and identify `processing_source` (`imu_onchip` for hardware-fused chips like `BNO085`/`BNO055`, `firmware_sw` for host/MCU software fusion, or `none` for raw-only chips like `MPU6050`/`ICM-42688-P`/`BMI270`).
  - Every IMU reading (`GET /v1/sensors/snapshot` and `/v1/ws` `telemetry.imu`) shall carry self-describing flags (`data_mode`, `processing_source`, `has_raw`, `has_processed`, `raw`, `processed`) so PC algorithms (V-SLAM wanting raw gyro/accel vs. HRI/ROS wanting fused quaternions) immediately know the provenance of the data.
  - Clients may switch `imu_mode` (`raw` | `processed` | `both`) via `POST /v1/sensors/config` when supported by the installed IMU driver; requesting an unsupported mode (e.g., `processed` on a raw-only IMU with `processing_source: "none"`) shall return HTTP `400 IMU_MODE_UNSUPPORTED`.
- **`FR-SENS-02` Multi-Sensor Polling & Streaming:** Expose live polling (`GET /v1/sensors/snapshot`) and configurable streaming rates (`POST /v1/sensors/config`) for the abstracted IMU, range/ToF matrix (`VL53L5CX` or equivalent), presence sensor (`HLK-LD2420` or equivalent), actuator feedback (`ST3215-HS` or equivalent), and optional fieldbus (`FDCAN1`).

### 2.8 PC Algorithm, OpenCV, LLM/MCP & ROS 2 / Gazebo Ecosystem (`FR-INT`)
- **`FR-INT-01` OpenCV Ready:** Provide direct RTSP URLs and JPEG snapshot bytes convertible in 2 lines to `numpy`/`cv2.Mat`, plus stereo calibration parameters (`K`, `D`, `R`, `T`, `baseline_m`) via `/v1/capabilities`.
- **`FR-INT-02` LLM / MCP Tool Friendly:** Provide clean, bounded, schema-validated JSON commands & base64/binary snapshot endpoints so an MCP server exposes tools like `cotbot_look_at`, `cotbot_capture_image`, `cotbot_display_text`, `cotbot_play_emotion`, `cotbot_speak`, `cotbot_get_sensors`.
- **`FR-INT-03` ROS 2 & Gazebo Ready:** Publish hardware-timestamped IMU, `JointState`, `Image`/`CameraInfo`, ToF `PointCloud2`, and radar topics via `firmware/sdk/ros2/`, AND support a **software mock/simulation hardware backend (`--sim`)** in the Linux daemon so Gazebo / CI / PC apps run against the exact `/v1` API without physical hardware!

---

## 3. Non-Functional Requirements (`NFR`)

| ID | Requirement | Target |
|---|---|---|
| `NFR-01` | Control command latency over `usb0` (host → servo UART write) | `< 15 ms` (`p99`) |
| `NFR-02` | Glass-to-glass H.264 latency over `usb0` (`720p30`) | `< 80 ms` |
| `NFR-03` | Telemetry & IMU jitter (hardware-timestamped on `ESP32-P4` / `STM32U585`) | `< 2 ms` |
| `NFR-04` | Watchdog safe stop on host disconnect / Linux hang | `≤ 500 ms` (configurable) |
| `NFR-05` | Storage write safety | Atomic temp-file rename + path traversal block + quota enforcement |
| `NFR-06` | Protocol compatibility | Backward-compatible SemVer within `/v1`; capability flags gate optional hardware |

---

## 4. Phased Implementation Plan

| Phase | Scope | Exit Criteria |
|---|---|---|
| **Phase 1 (Current Target)** | Shared protocol specs (`openapi.yaml`, `ws_messages.schema.json`, synced C/Python constants) + separate project scaffolds (`mcu-esp32p4`, `ard-unoq/stm32-rt`, `ard-unoq/linux-qrb2210`, `sdk`) + **working Phase 1 bring-up**: USB-NCM + Wi-Fi/mDNS config, `/v1/info`, `/v1/capabilities`, `/v1/health`, `/v1/storage/*` CRUD, `/v1/ws` hello/heartbeat/command router, watchdog state machine, mock hardware backend, and automated end-to-end tests | Schema validation passes, C protocol/watchdog unit tests compile & pass, Linux daemon boots and passes live HTTP + WebSocket + storage + motion/display/sensor contract tests via Python SDK |
| **Phase 2** | Real hardware drivers: `ST3215-HS` `1 Mbps` UART, `BNO085`, `VL53L5CX`, `HLK-LD2420`, `FDCAN1`, `arduino-router` STM32↔QRB2210 link | Live 100 Hz telemetry & verified soft-limit pan/tilt motion on bench hardware |
| **Phase 3** | Hardware H.264 RTSP/WebRTC streaming (`OV5647` / dual stereo `IMX219`), dynamic resolution/FPS/AF switching, hardware JPEG & stereo snapshots | Verified `cv2.VideoCapture` + `ffplay` streams and snapshot capture |
| **Phase 4** | Layered DSI display engines (`LVGL 9` + `PPA` on `ESP32-P4`; Wayland/DRM GPU on `QRB2210`) with face, image, animation, camera preview, text & touch | 60 FPS face + live camera viewfinder + user image/text uploads on real LCDs |
| **Phase 5** | Full-duplex `INMP441` + speaker audio pipeline with local AEC, 2-mic DOA, and stored audio playback | Clean barge-in & DOA tracking on hardware |
| **Phase 6** | Full ROS 2 / Gazebo bridge node + live MCP server + OpenCV stereo V-SLAM demos | End-to-end ROS 2 + LLM/MCP demos on `mcu-mod` and `ard-mod` |
