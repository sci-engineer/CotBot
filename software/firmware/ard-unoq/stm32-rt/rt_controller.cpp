// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
#include "rt_controller.h"

#include <cmath>
#include <cstring>

namespace cotbot {

void RtController::init(uint32_t watchdog_ms, IImuDriver *imu_driver, IActuatorDriver *actuator_driver) {
    cotbot_watchdog_init(&wd_, watchdog_ms);
    imu_drv_ = imu_driver ? imu_driver : &default_imu_;
    act_drv_ = actuator_driver;

    std::memset(&motion_, 0, sizeof(motion_));
    motion_.mode = COTBOT_MOTION_ACTIVE;
    motion_.max_vel_deg_s = COTBOT_DEFAULT_VEL_DEG_S;
    motion_.acc_deg_s2 = COTBOT_DEFAULT_ACC_DEG_S2;
    motion_.bus_voltage_v = 12.0f;

    std::memset(&sensors_, 0, sizeof(sensors_));
    for (int i = 0; i < 64; ++i) {
        sensors_.tof_mm[i] = 1200U;
    }
    imu_drv_->readSample(0, sensors_.imu);
    last_step_ms_ = 0;
}

void RtController::setImuDriver(IImuDriver *imu_driver) {
    imu_drv_ = imu_driver ? imu_driver : &default_imu_;
    imu_drv_->readSample(sensors_.timestamp_us, sensors_.imu);
}

void RtController::getImuCaps(cotbot_imu_caps_t &out) const {
    if (imu_drv_) imu_drv_->getCaps(out);
    else std::memset(&out, 0, sizeof(out));
}

int RtController::setImuMode(cotbot_imu_data_mode_t mode) {
    if (!imu_drv_) return -ENODEV;
    int rc = imu_drv_->setMode(mode);
    if (rc == 0) imu_drv_->readSample(sensors_.timestamp_us, sensors_.imu);
    return rc;
}

void RtController::feedWatchdog(uint32_t now_ms, uint32_t new_timeout_ms) {
    if (new_timeout_ms >= COTBOT_WATCHDOG_MIN_MS && new_timeout_ms <= COTBOT_WATCHDOG_MAX_MS) {
        wd_.timeout_ms = new_timeout_ms;
    }
    cotbot_watchdog_feed(&wd_, now_ms);
}

void RtController::setTarget(float pan_deg, float tilt_deg, float max_vel_deg_s, float acc_deg_s2) {
    motion_.mode = COTBOT_MOTION_ACTIVE;
    motion_.target_pan_deg = cotbot_clamp_pan_deg(pan_deg);
    motion_.target_tilt_deg = cotbot_clamp_tilt_deg(tilt_deg);
    if (max_vel_deg_s >= 1.0f) {
        motion_.max_vel_deg_s = cotbot_clampf(max_vel_deg_s, 1.0f, COTBOT_MAX_VEL_DEG_S);
    }
    if (acc_deg_s2 >= 10.0f) {
        motion_.acc_deg_s2 = cotbot_clampf(acc_deg_s2, 10.0f, 1000.0f);
    }
    motion_.moving = true;
    if (act_drv_) {
        (void)act_drv_->writeTarget(motion_.target_pan_deg, motion_.target_tilt_deg,
                                    motion_.max_vel_deg_s, motion_.acc_deg_s2);
    }
}

void RtController::setMode(cotbot_motion_mode_t mode) {
    motion_.mode = mode;
    if (mode == COTBOT_MOTION_PARK) {
        motion_.target_pan_deg = 0.0f;
        motion_.target_tilt_deg = 0.0f;
        motion_.moving = true;
    } else if (mode == COTBOT_MOTION_TORQUE_OFF || mode == COTBOT_MOTION_COMPLIANT) {
        motion_.target_pan_deg = motion_.pan_deg;
        motion_.target_tilt_deg = motion_.tilt_deg;
        motion_.moving = false;
    }
    if (act_drv_) (void)act_drv_->setMode(mode);
}

void RtController::stop() {
    motion_.target_pan_deg = motion_.pan_deg;
    motion_.target_tilt_deg = motion_.tilt_deg;
    motion_.moving = false;
}

void RtController::step(uint32_t now_ms) {
    float dt_s = (last_step_ms_ > 0 && now_ms > last_step_ms_)
        ? (static_cast<float>(now_ms - last_step_ms_) / 1000.0f)
        : 0.005f;
    if (dt_s > 0.1f) dt_s = 0.1f;
    last_step_ms_ = now_ms;

    if (cotbot_watchdog_poll(&wd_, now_ms)) {
        stop();
        return;
    }

    if (motion_.mode == COTBOT_MOTION_ACTIVE || motion_.mode == COTBOT_MOTION_PARK) {
        const float max_step = motion_.max_vel_deg_s * dt_s;
        const float dp = motion_.target_pan_deg - motion_.pan_deg;
        const float dt = motion_.target_tilt_deg - motion_.tilt_deg;
        motion_.pan_deg = (std::fabs(dp) <= max_step)
            ? motion_.target_pan_deg
            : (motion_.pan_deg + ((dp > 0.0f) ? max_step : -max_step));
        motion_.tilt_deg = (std::fabs(dt) <= max_step)
            ? motion_.target_tilt_deg
            : (motion_.tilt_deg + ((dt > 0.0f) ? max_step : -max_step));
        motion_.moving = (std::fabs(motion_.target_pan_deg - motion_.pan_deg) > 0.05f) ||
                         (std::fabs(motion_.target_tilt_deg - motion_.tilt_deg) > 0.05f);
    } else {
        motion_.moving = false;
    }
    sensors_.timestamp_us = static_cast<uint64_t>(now_ms) * 1000ULL;
    if (imu_drv_) imu_drv_->readSample(sensors_.timestamp_us, sensors_.imu);
}

} // namespace cotbot
