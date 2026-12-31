// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
#include <cassert>
#include <cerrno>
#include <cmath>
#include <cstdio>
#include <cstring>

#include "protocol_constants.h"
#include "rt_controller.h"

int main(void) {
    /* 1. Shared protocol_constants.h checks */
    static_assert(sizeof(cotbot_audio_hdr_t) == 16, "CBA1 audio header must be 16 bytes");
    assert(cotbot_clamp_pan_deg(999.0f) == COTBOT_PAN_MAX_DEG);
    assert(cotbot_clamp_pan_deg(-999.0f) == COTBOT_PAN_MIN_DEG);
    assert(cotbot_clamp_tilt_deg(99.0f) == COTBOT_TILT_MAX_DEG);
    assert(cotbot_clamp_tilt_deg(-99.0f) == COTBOT_TILT_MIN_DEG);

    uint16_t t_pan = cotbot_deg_to_servo_ticks(90.0f, COTBOT_PAN_GEAR_RATIO);
    assert(std::fabs(cotbot_servo_ticks_to_deg(t_pan, COTBOT_PAN_GEAR_RATIO) - 90.0f) < 0.2f);
    uint16_t t_tilt = cotbot_deg_to_servo_ticks(-30.0f, COTBOT_TILT_GEAR_RATIO);
    assert(std::fabs(cotbot_servo_ticks_to_deg(t_tilt, COTBOT_TILT_GEAR_RATIO) - (-30.0f)) < 0.2f);

    /* 2. ard-unoq STM32U585 RtController with pluggable IImuDriver */
    cotbot_imu_caps_t ic;
    cotbot::RawMemsMockImuDriver mpu6050("MPU6050");
    cotbot::RtController rt;
    rt.init(250, &mpu6050);
    rt.getImuCaps(ic);
    assert(ic.processing_source == COTBOT_IMU_PROC_NONE && std::strcmp(ic.model, "MPU6050") == 0);
    assert(rt.setImuMode(COTBOT_IMU_MODE_PROCESSED) == -ENOTSUP);
    assert(rt.sensors().imu.has_raw && !rt.sensors().imu.has_processed);

    rt.feedWatchdog(1000);
    rt.setTarget(-200.0f, 55.0f, 100.0f, 200.0f);
    assert(rt.motion().target_pan_deg == COTBOT_PAN_MIN_DEG);
    assert(rt.motion().target_tilt_deg == COTBOT_TILT_MAX_DEG);
    rt.step(1300);
    assert(rt.watchdogState() == COTBOT_WD_TRIPPED && !rt.motion().moving);

    std::printf("C/C++ unit tests PASSED (protocol + ard-unoq stm32 RtController)\n");
    return 0;
}
