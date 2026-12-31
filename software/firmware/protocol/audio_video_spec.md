# CotBot — Audio, Video & Binary Framing Specification (`v1`)

Companion wire-format specification to [`openapi.yaml`](openapi.yaml) and [`ws_messages.schema.json`](ws_messages.schema.json) for consuming CotBot head streams in **OpenCV**, **FFmpeg/GStreamer**, **LLM/MCP pipelines**, and **ROS 2 / Gazebo**.

---

## 1. H.264 Video Endpoints (`RTSP` & Optional `WebRTC`)

| Stream | `mcu-mod` (`ESP32-P4`) | `ard-mod` (`Arduino UNO Q`) | Default Preset |
|---|---|---|---|
| **Primary / Left Camera** | `rtsp://<host>:8554/cam0` (`OV5647`) | `rtsp://<host>:8554/cam0` (`CSI0` Left `IMX219`) | `1280×720@30`, `3 Mbps` H.264 |
| **Right Camera** | *N/A* | `rtsp://<host>:8554/cam1` (`CSI1` Right `IMX219`) | `1280×720@30`, `3 Mbps` H.264 |
| **Frame-Synced Stereo SBS** | *N/A* | `rtsp://<host>:8554/stereo_sbs` (`Left\|Right` side-by-side) | `2560×720@30`, `6 Mbps` H.264 |
| **Browser WebRTC (WHEP)** | *Optional (`esp_webrtc`)* | `http://<host>:8889/{cam0,cam1,stereo_sbs}/whep` | Hardware H.264 passthrough |

- **Bitstream:** Annex-B H.264 (`Baseline` on `mcu-mod`, `Baseline`/`Main` on `ard-mod`), `SPS` + `PPS` prepended before every IDR keyframe so late-joining OpenCV/ROS 2 subscribers decode on the very first keyframe (`POST /v1/camera/{id}/keyframe` forces an instant IDR).
- **Zero-Latency OpenCV Consumption Example:**
  ```python
  import cv2
  cap = cv2.VideoCapture("rtsp://10.42.0.2:8554/cam0", cv2.CAP_FFMPEG)
  cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
  ok, frame = cap.read()
  ```

---

## 2. Full-Duplex Audio Framing (`/v1/audio/ws` & `RTP/UDP`)

### 2.1 Binary WebSocket Frame Header (`/v1/audio/ws`)
Every binary WebSocket message in either direction (head mics → host, or host TTS → head speaker) uses the exact **16-byte little-endian header** defined in `cotbot_audio_hdr_t` ([`protocol_constants.h`](protocol_constants.h)):

| Offset | Type | Field | Description |
|---:|---|---|---|
| `0` | `uint32` | `magic` | `0x43424131` (`"CBA1"`) |
| `4` | `uint8` | `codec` | `0 = PCM16LE`, `1 = Opus` |
| `5` | `uint8` | `channels` | `1 = Mono (speaker / AEC-clean mic)`, `2 = Stereo (INMP441 L+R for DOA)` |
| `6` | `uint16` | `sample_rate_khz` | `16` or `48` |
| `8` | `uint32` | `seq` | Monotonic frame sequence number (`20 ms` cadence) |
| `12` | `uint32` | `ts_ms` | Head monotonic timestamp in milliseconds |
| `16..N` | `uint8[]` | `payload` | Encoded Opus packet or raw `int16_t` interleaved PCM samples |

### 2.2 Low-Latency RTP/UDP Ports (Optional Direct Audio)
- **Head Mic → Host:** UDP port `5004` (`RTP PT=111` Opus 48 kHz or `PT=96` L16 16 kHz).
- **Host Speaker → Head:** UDP port `5006` (same payload types; fed into head AEC reference buffer automatically).

---

## 3. Stored Motion Choreography Format (`storage/motions/*.json`)

Stored or inline motion tracks combine smooth pan/tilt trajectories with synchronized eye expressions and stored audio clips:

```json
{
  "name": "friendly_nod",
  "version": "1.0",
  "keyframes": [
    { "t_ms": 0,   "pan_deg": 0.0,  "tilt_deg": 0.0,   "expression": "happy", "audio_asset": "chime.wav" },
    { "t_ms": 220, "pan_deg": 0.0,  "tilt_deg": -14.0, "gaze_y": -0.4 },
    { "t_ms": 480, "pan_deg": 0.0,  "tilt_deg": 6.0,   "gaze_y": 0.2 },
    { "t_ms": 750, "pan_deg": 0.0,  "tilt_deg": 0.0,   "expression": "neutral", "gaze_y": 0.0 }
  ]
}
```
