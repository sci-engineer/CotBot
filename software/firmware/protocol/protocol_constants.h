// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/**
 * @file protocol_constants.h
 * @brief Shared CotBot Head Protocol v1 constants, capability bitmasks, safety limits & binary headers.
 *
 * Included by BOTH `firmware/mcu-esp32p4` (ESP-IDF) and `firmware/ard-unoq/stm32-rt` (STM32U585)
 * and kept 1:1 in sync with `firmware/protocol/protocol_constants.py`.
 */

#ifndef COTBOT_PROTOCOL_CONSTANTS_H
#define COTBOT_PROTOCOL_CONSTANTS_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* --- Protocol & Versioning ------------------------------------------------------------------ */
#define COTBOT_PROTOCOL_VERSION_STR     "1.0.0"
#define COTBOT_PROTOCOL_MAJOR           1U
#define COTBOT_PROTOCOL_MINOR           0U
#define COTBOT_PROTOCOL_PATCH           0U

/* --- Default Network & Service Ports -------------------------------------------------------- */
#define COTBOT_USB_HEAD_IP              "10.42.0.2"
#define COTBOT_USB_HOST_IP              "10.42.0.10"
#define COTBOT_USB_NETMASK              "255.255.255.0"
#define COTBOT_MDNS_HOSTNAME            "cotbot-head"
#define COTBOT_MDNS_SERVICE_TYPE        "_cotbot"
#define COTBOT_MDNS_SERVICE_PROTO       "_tcp"

#define COTBOT_HTTP_PORT                8080U
#define COTBOT_RTSP_PORT                8554U
#define COTBOT_WEBRTC_PORT              8889U
#define COTBOT_AUDIO_MIC_RTP_PORT       5004U
#define COTBOT_AUDIO_SPK_RTP_PORT       5006U

/* --- Capability Bitmask (`HeadCapabilities.capability_flags`) ------------------------------- */
#define COTBOT_CAP_CAM_SINGLE           (1UL << 0)
#define COTBOT_CAP_CAM_STEREO           (1UL << 1)
#define COTBOT_CAP_H264_HW              (1UL << 2)
#define COTBOT_CAP_JPEG_SNAPSHOT        (1UL << 3)
#define COTBOT_CAP_AUTOFOCUS            (1UL << 4)
#define COTBOT_CAP_DISPLAY_DSI          (1UL << 5)
#define COTBOT_CAP_DISPLAY_TOUCH        (1UL << 6)
#define COTBOT_CAP_DISPLAY_CAM_PREVIEW  (1UL << 7)
#define COTBOT_CAP_AUDIO_MIC_STEREO     (1UL << 8)
#define COTBOT_CAP_AUDIO_SPEAKER        (1UL << 9)
#define COTBOT_CAP_AUDIO_AEC            (1UL << 10)
#define COTBOT_CAP_AUDIO_DOA            (1UL << 11)
#define COTBOT_CAP_MOTION_PAN_TILT      (1UL << 12)
#define COTBOT_CAP_MOTION_COMPLIANCE    (1UL << 13)
#define COTBOT_CAP_MOTION_CHOREOGRAPHY  (1UL << 14)
#define COTBOT_CAP_SENSOR_IMU           (1UL << 15)
#define COTBOT_CAP_SENSOR_TOF_8X8       (1UL << 16)
#define COTBOT_CAP_SENSOR_RADAR         (1UL << 17)
#define COTBOT_CAP_CAN_FD               (1UL << 18)
#define COTBOT_CAP_STORAGE_WRITABLE     (1UL << 19)
#define COTBOT_CAP_USB_NCM              (1UL << 20)
#define COTBOT_CAP_WIFI                 (1UL << 21)
#define COTBOT_CAP_AUTH_REQUIRED        (1UL << 22)
#define COTBOT_CAP_IMU_RAW              (1UL << 23)
#define COTBOT_CAP_IMU_PROCESSED_HW     (1UL << 24)
#define COTBOT_CAP_IMU_PROCESSED_SW     (1UL << 25)

#define COTBOT_CAP_MASK_MCU_MOD ( \
    COTBOT_CAP_CAM_SINGLE | COTBOT_CAP_H264_HW | COTBOT_CAP_JPEG_SNAPSHOT | COTBOT_CAP_AUTOFOCUS | \
    COTBOT_CAP_DISPLAY_DSI | COTBOT_CAP_DISPLAY_TOUCH | COTBOT_CAP_DISPLAY_CAM_PREVIEW | \
    COTBOT_CAP_AUDIO_MIC_STEREO | COTBOT_CAP_AUDIO_SPEAKER | COTBOT_CAP_AUDIO_AEC | COTBOT_CAP_AUDIO_DOA | \
    COTBOT_CAP_MOTION_PAN_TILT | COTBOT_CAP_MOTION_COMPLIANCE | COTBOT_CAP_MOTION_CHOREOGRAPHY | \
    COTBOT_CAP_SENSOR_IMU | COTBOT_CAP_IMU_RAW | COTBOT_CAP_IMU_PROCESSED_HW | \
    COTBOT_CAP_SENSOR_TOF_8X8 | COTBOT_CAP_SENSOR_RADAR | \
    COTBOT_CAP_STORAGE_WRITABLE | COTBOT_CAP_USB_NCM | COTBOT_CAP_WIFI | COTBOT_CAP_AUTH_REQUIRED \
)

#define COTBOT_CAP_MASK_ARD_MOD ( \
    COTBOT_CAP_MASK_MCU_MOD | COTBOT_CAP_CAM_STEREO | COTBOT_CAP_CAN_FD \
)

/* --- Mechanical & Servo Safety Limits (Matches build123d/robot-shell/params.py) ------------- */
#define COTBOT_SERVO_BAUD_RATE          1000000UL
#define COTBOT_SERVO_ID_PAN             1U
#define COTBOT_SERVO_ID_TILT            2U
#define COTBOT_SERVO_CENTER_TICKS       2048U
#define COTBOT_SERVO_TICKS_PER_REV      4096U

#define COTBOT_PAN_GEAR_RATIO           1.0f           /* 32T : 32T straight involute */
#define COTBOT_TILT_GEAR_RATIO          (40.0f / 18.0f)/* 2.222:1 rodless straight involute spur */
#define COTBOT_PAN_MIN_DEG              (-168.0f)      /* Inside +-170.2 deg V-groove stop */
#define COTBOT_PAN_MAX_DEG              (168.0f)
#define COTBOT_TILT_MIN_DEG             (-60.0f)       /* Look DOWN; inside -63.0 deg stop */
#define COTBOT_TILT_MAX_DEG             (35.0f)        /* Look UP; inside +38.0 deg stop */
#define COTBOT_MAX_VEL_DEG_S            300.0f
#define COTBOT_DEFAULT_VEL_DEG_S        120.0f
#define COTBOT_DEFAULT_ACC_DEG_S2       250.0f

#define COTBOT_WATCHDOG_DEFAULT_MS      500U
#define COTBOT_WATCHDOG_MIN_MS          100U
#define COTBOT_WATCHDOG_MAX_MS          10000U
#define COTBOT_SERVO_OVERTEMP_C         65U
#define COTBOT_BUS_UNDERVOLT_MV         10500U

/* --- Binary Audio WebSocket Frame Header (`CBA1`, 16 bytes LE) ------------------------------ */
#define COTBOT_AUDIO_FRAME_MAGIC        0x43424131UL   /* "CBA1" */
#define COTBOT_AUDIO_CODEC_PCM16        0U
#define COTBOT_AUDIO_CODEC_OPUS         1U

typedef struct __attribute__((packed)) {
    uint32_t magic;
    uint8_t  codec;
    uint8_t  channels;
    uint16_t sample_rate_khz;
    uint32_t seq;
    uint32_t ts_ms;
} cotbot_audio_hdr_t;

/* --- Shared Motion Safety Helpers (Header-Only, Host-Testable) ------------------------------ */
typedef enum {
    COTBOT_MOTION_ACTIVE     = 0,
    COTBOT_MOTION_COMPLIANT  = 1,
    COTBOT_MOTION_TORQUE_OFF = 2,
    COTBOT_MOTION_PARK       = 3
} cotbot_motion_mode_t;

typedef enum {
    COTBOT_WD_IDLE    = 0,
    COTBOT_WD_ARMED   = 1,
    COTBOT_WD_TRIPPED = 2
} cotbot_watchdog_state_t;

/* --- API Authentication Roles & Constant-Time Token Verification ---------------------------- */
typedef enum {
    COTBOT_ROLE_NONE     = 0,
    COTBOT_ROLE_VIEWER   = 1, /* Read-only info, capabilities, health, sensors, snapshots */
    COTBOT_ROLE_OPERATOR = 2, /* Control motion, display, audio, camera, storage, CAN     */
    COTBOT_ROLE_ADMIN    = 3  /* Full control + token rotation + system reboot            */
} cotbot_auth_role_t;

static inline bool cotbot_auth_verify_token(const char *provided, const char *expected) {
    if (!provided || !expected) return false;
    size_t len_p = 0, len_e = 0;
    while (provided[len_p] != '\0') ++len_p;
    while (expected[len_e] != '\0') ++len_e;
    if (len_e == 0 || len_p != len_e) return false;
    uint8_t diff = 0;
    for (size_t i = 0; i < len_e; ++i) {
        diff |= (uint8_t)((uint8_t)provided[i] ^ (uint8_t)expected[i]);
    }
    return diff == 0;
}

/* --- Abstract IMU Contract (Raw vs. On-Chip Processed vs. Firmware Software Fusion) --------- */
typedef enum {
    COTBOT_IMU_MODE_RAW       = 0,
    COTBOT_IMU_MODE_PROCESSED = 1,
    COTBOT_IMU_MODE_BOTH      = 2
} cotbot_imu_data_mode_t;

typedef enum {
    COTBOT_IMU_PROC_NONE        = 0, /* Raw-only MEMS (e.g. MPU6050, ICM-42688-P, BMI270) */
    COTBOT_IMU_PROC_IMU_ONCHIP  = 1, /* Hardware on-chip fusion (e.g. BNO085, BNO055)     */
    COTBOT_IMU_PROC_FIRMWARE_SW = 2  /* Raw IMU + host/MCU software fusion (Madgwick/EKF) */
} cotbot_imu_proc_source_t;

static inline const char *cotbot_imu_mode_str(cotbot_imu_data_mode_t m) {
    switch (m) {
        case COTBOT_IMU_MODE_RAW:       return "raw";
        case COTBOT_IMU_MODE_PROCESSED: return "processed";
        default:                        return "both";
    }
}

static inline const char *cotbot_imu_proc_str(cotbot_imu_proc_source_t s) {
    switch (s) {
        case COTBOT_IMU_PROC_IMU_ONCHIP:  return "imu_onchip";
        case COTBOT_IMU_PROC_FIRMWARE_SW: return "firmware_sw";
        default:                          return "none";
    }
}

typedef struct {
    bool                     present;
    char                     driver[32];
    char                     model[32];
    uint8_t                  axes;                  /* 6 or 9 */
    bool                     supports_raw;
    bool                     supports_processed;
    cotbot_imu_data_mode_t   active_mode;
    cotbot_imu_proc_source_t processing_source;
    bool                     raw_has_accel;
    bool                     raw_has_gyro;
    bool                     raw_has_mag;
    bool                     raw_has_temp;
    bool                     proc_has_quat;
    bool                     proc_has_linear_accel;
    bool                     proc_has_gravity;
    bool                     proc_has_euler;
    uint16_t                 max_rate_hz;
} cotbot_imu_caps_t;

typedef struct {
    float accel_m_s2[3];
    float gyro_rad_s[3];
    bool  has_mag;
    float mag_ut[3];
    bool  has_temp;
    float temp_c;
} cotbot_imu_raw_t;

typedef struct {
    float quat_xyzw[4];
    float linear_accel_m_s2[3];
    float gravity_m_s2[3];
    float euler_deg[3];
    int   cal_accuracy; /* 0..3 */
} cotbot_imu_processed_t;

typedef struct {
    uint64_t                 timestamp_us;
    char                     driver[32];
    char                     model[32];
    cotbot_imu_data_mode_t   data_mode;
    cotbot_imu_proc_source_t processing_source;
    bool                     has_raw;
    bool                     has_processed;
    cotbot_imu_raw_t         raw;
    cotbot_imu_processed_t   processed;
} cotbot_imu_sample_t;

static inline float cotbot_clampf(float v, float lo, float hi) {
    return (v < lo) ? lo : ((v > hi) ? hi : v);
}

static inline float cotbot_clamp_pan_deg(float deg) {
    return cotbot_clampf(deg, COTBOT_PAN_MIN_DEG, COTBOT_PAN_MAX_DEG);
}

static inline float cotbot_clamp_tilt_deg(float deg) {
    return cotbot_clampf(deg, COTBOT_TILT_MIN_DEG, COTBOT_TILT_MAX_DEG);
}

static inline uint16_t cotbot_deg_to_servo_ticks(float head_deg, float gear_ratio) {
    float motor_deg = head_deg * gear_ratio;
    float ticks = (float)COTBOT_SERVO_CENTER_TICKS + (motor_deg / 360.0f) * (float)COTBOT_SERVO_TICKS_PER_REV;
    if (ticks < 0.0f) ticks = 0.0f;
    if (ticks > 4095.0f) ticks = 4095.0f;
    return (uint16_t)(ticks + 0.5f);
}

static inline float cotbot_servo_ticks_to_deg(uint16_t ticks, float gear_ratio) {
    float motor_deg = (((float)ticks - (float)COTBOT_SERVO_CENTER_TICKS) / (float)COTBOT_SERVO_TICKS_PER_REV) * 360.0f;
    return motor_deg / gear_ratio;
}

typedef struct {
    uint32_t timeout_ms;
    uint32_t last_feed_ms;
    cotbot_watchdog_state_t state;
} cotbot_watchdog_t;

static inline void cotbot_watchdog_init(cotbot_watchdog_t *wd, uint32_t timeout_ms) {
    if (timeout_ms < COTBOT_WATCHDOG_MIN_MS) timeout_ms = COTBOT_WATCHDOG_MIN_MS;
    if (timeout_ms > COTBOT_WATCHDOG_MAX_MS) timeout_ms = COTBOT_WATCHDOG_MAX_MS;
    wd->timeout_ms = timeout_ms;
    wd->last_feed_ms = 0U;
    wd->state = COTBOT_WD_IDLE;
}

static inline void cotbot_watchdog_feed(cotbot_watchdog_t *wd, uint32_t now_ms) {
    wd->last_feed_ms = now_ms;
    wd->state = COTBOT_WD_ARMED;
}

static inline bool cotbot_watchdog_poll(cotbot_watchdog_t *wd, uint32_t now_ms) {
    if (wd->state != COTBOT_WD_ARMED) {
        return wd->state == COTBOT_WD_TRIPPED;
    }
    if ((uint32_t)(now_ms - wd->last_feed_ms) > wd->timeout_ms) {
        wd->state = COTBOT_WD_TRIPPED;
        return true;
    }
    return false;
}

#ifdef __cplusplus
}
#endif

#endif /* COTBOT_PROTOCOL_CONSTANTS_H */
