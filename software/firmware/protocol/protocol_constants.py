# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Shared CotBot Head Protocol v1 constants — synced 1:1 with `protocol_constants.h`."""

PROTOCOL_VERSION = "1.0.0"

# Default Network & Service Ports
USB_HEAD_IP = "10.42.0.2"
USB_HOST_IP = "10.42.0.10"
USB_NETMASK = "255.255.255.0"
MDNS_HOSTNAME = "cotbot-head"
MDNS_SERVICE_TYPE = "_cotbot._tcp.local."

HTTP_PORT = 8080
RTSP_PORT = 8554
WEBRTC_PORT = 8889
AUDIO_MIC_RTP_PORT = 5004
AUDIO_SPK_RTP_PORT = 5006

# Capability Bitmask (matches COTBOT_CAP_* in protocol_constants.h)
CAP_CAM_SINGLE = 1 << 0
CAP_CAM_STEREO = 1 << 1
CAP_H264_HW = 1 << 2
CAP_JPEG_SNAPSHOT = 1 << 3
CAP_AUTOFOCUS = 1 << 4
CAP_DISPLAY_DSI = 1 << 5
CAP_DISPLAY_TOUCH = 1 << 6
CAP_DISPLAY_CAM_PREVIEW = 1 << 7
CAP_AUDIO_MIC_STEREO = 1 << 8
CAP_AUDIO_SPEAKER = 1 << 9
CAP_AUDIO_AEC = 1 << 10
CAP_AUDIO_DOA = 1 << 11
CAP_MOTION_PAN_TILT = 1 << 12
CAP_MOTION_COMPLIANCE = 1 << 13
CAP_MOTION_CHOREOGRAPHY = 1 << 14
CAP_SENSOR_IMU = 1 << 15
CAP_SENSOR_TOF_8X8 = 1 << 16
CAP_SENSOR_RADAR = 1 << 17
CAP_CAN_FD = 1 << 18
CAP_STORAGE_WRITABLE = 1 << 19
CAP_USB_NCM = 1 << 20
CAP_WIFI = 1 << 21
CAP_AUTH_REQUIRED = 1 << 22
CAP_IMU_RAW = 1 << 23
CAP_IMU_PROCESSED_HW = 1 << 24
CAP_IMU_PROCESSED_SW = 1 << 25

CAP_MASK_MCU_MOD = (
    CAP_CAM_SINGLE | CAP_H264_HW | CAP_JPEG_SNAPSHOT | CAP_AUTOFOCUS
    | CAP_DISPLAY_DSI | CAP_DISPLAY_TOUCH | CAP_DISPLAY_CAM_PREVIEW
    | CAP_AUDIO_MIC_STEREO | CAP_AUDIO_SPEAKER | CAP_AUDIO_AEC | CAP_AUDIO_DOA
    | CAP_MOTION_PAN_TILT | CAP_MOTION_COMPLIANCE | CAP_MOTION_CHOREOGRAPHY
    | CAP_SENSOR_IMU | CAP_IMU_RAW | CAP_IMU_PROCESSED_HW
    | CAP_SENSOR_TOF_8X8 | CAP_SENSOR_RADAR
    | CAP_STORAGE_WRITABLE | CAP_USB_NCM | CAP_WIFI | CAP_AUTH_REQUIRED
)

CAP_MASK_ARD_MOD = CAP_MASK_MCU_MOD | CAP_CAM_STEREO | CAP_CAN_FD

# Auth Roles & Ordering (viewer < operator < admin)
AUTH_ROLES = ("viewer", "operator", "admin")
AUTH_ROLE_LEVEL = {"none": 0, "viewer": 1, "operator": 2, "admin": 3}

# Abstract IMU Data Modes & Processing Sources
IMU_DATA_MODES = ("raw", "processed", "both")
IMU_PROCESSING_SOURCES = ("none", "imu_onchip", "firmware_sw")

# Mechanical & Safety Limits
SERVO_BAUD_RATE = 1_000_000
SERVO_ID_PAN = 1
SERVO_ID_TILT = 2
PAN_GEAR_RATIO = 1.0
TILT_GEAR_RATIO = 40.0 / 18.0
PAN_MIN_DEG = -168.0
PAN_MAX_DEG = 168.0
TILT_MIN_DEG = -60.0
TILT_MAX_DEG = 35.0
MAX_VEL_DEG_S = 300.0
DEFAULT_VEL_DEG_S = 120.0
DEFAULT_ACC_DEG_S2 = 250.0
WATCHDOG_DEFAULT_MS = 500
WATCHDOG_MIN_MS = 100
WATCHDOG_MAX_MS = 10_000

# Storage Namespaces
STORAGE_NAMESPACES = ("images", "animations", "audio", "motions", "calibration")

# Binary Audio WebSocket Frame Header ("CBA1", 16 bytes LE: <IBBHII)
AUDIO_FRAME_MAGIC = 0x43424131
AUDIO_FRAME_STRUCT = "<IBBHII"
AUDIO_CODEC_PCM16 = 0
AUDIO_CODEC_OPUS = 1


def clamp_pan_deg(deg: float) -> float:
    return max(PAN_MIN_DEG, min(PAN_MAX_DEG, float(deg)))


def clamp_tilt_deg(deg: float) -> float:
    return max(TILT_MIN_DEG, min(TILT_MAX_DEG, float(deg)))
