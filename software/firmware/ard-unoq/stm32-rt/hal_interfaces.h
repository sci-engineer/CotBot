// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/**
 * @file hal_interfaces.h
 * @brief Hardware-independent C++ driver interfaces for Arduino UNO Q STM32U585 RT-MCU.
 *
 * Allows swapping IMU (BNO085 on-chip fused vs. ICM-42688-P/MPU6050 raw), actuator bus
 * (ST3215-HS vs. Dynamixel/PWM), range sensor, or presence sensor without modifying RtController.
 */

#ifndef COTBOT_ARD_HAL_INTERFACES_H
#define COTBOT_ARD_HAL_INTERFACES_H

#include <cerrno>
#include <cstdio>
#include <cstring>
#include <stdint.h>
#include "protocol_constants.h"

namespace cotbot {

class IImuDriver {
public:
    virtual ~IImuDriver() = default;
    virtual void getCaps(cotbot_imu_caps_t &out) const = 0;
    virtual int  setMode(cotbot_imu_data_mode_t mode) = 0;
    virtual int  readSample(uint64_t now_us, cotbot_imu_sample_t &out) = 0;
};

class IActuatorDriver {
public:
    virtual ~IActuatorDriver() = default;
    virtual const char *driverName() const = 0;
    virtual const char *modelName() const = 0;
    virtual int writeTarget(float pan_deg, float tilt_deg, float vel_deg_s, float acc_deg_s2) = 0;
    virtual int setMode(cotbot_motion_mode_t mode) = 0;
};

/* Default hardware-fused 9-DOF IMU reference driver (e.g., BNO085 over Qwiic I2C4) */
class Bno085MockImuDriver final : public IImuDriver {
public:
    void getCaps(cotbot_imu_caps_t &c) const override {
        std::memset(&c, 0, sizeof(c));
        c.present = true;
        std::snprintf(c.driver, sizeof(c.driver), "bno085_i2c4");
        std::snprintf(c.model, sizeof(c.model), "BNO085");
        c.axes = 9;
        c.supports_raw = true;
        c.supports_processed = true;
        c.active_mode = mode_;
        c.processing_source = COTBOT_IMU_PROC_IMU_ONCHIP;
        c.raw_has_accel = c.raw_has_gyro = c.raw_has_mag = c.raw_has_temp = true;
        c.proc_has_quat = c.proc_has_linear_accel = c.proc_has_gravity = c.proc_has_euler = true;
        c.max_rate_hz = 400;
    }

    int setMode(cotbot_imu_data_mode_t mode) override {
        mode_ = mode;
        return 0;
    }

    int readSample(uint64_t now_us, cotbot_imu_sample_t &s) override {
        std::memset(&s, 0, sizeof(s));
        s.timestamp_us = now_us;
        std::snprintf(s.driver, sizeof(s.driver), "bno085_i2c4");
        std::snprintf(s.model, sizeof(s.model), "BNO085");
        s.data_mode = mode_;
        s.processing_source = COTBOT_IMU_PROC_IMU_ONCHIP;
        s.has_raw = (mode_ == COTBOT_IMU_MODE_RAW || mode_ == COTBOT_IMU_MODE_BOTH);
        s.has_processed = (mode_ == COTBOT_IMU_MODE_PROCESSED || mode_ == COTBOT_IMU_MODE_BOTH);
        if (s.has_raw) {
            s.raw.accel_m_s2[2] = 9.81f;
            s.raw.has_mag = true;
            s.raw.mag_ut[2] = 42.0f;
            s.raw.has_temp = true;
            s.raw.temp_c = 31.0f;
        }
        if (s.has_processed) {
            s.processed.quat_xyzw[3] = 1.0f;
            s.processed.gravity_m_s2[2] = 9.81f;
            s.processed.cal_accuracy = 3;
        }
        return 0;
    }

private:
    cotbot_imu_data_mode_t mode_{COTBOT_IMU_MODE_BOTH};
};

/* Alternate raw-only 6-DOF MEMS IMU reference driver (e.g., ICM-42688-P / MPU6050) */
class RawMemsMockImuDriver final : public IImuDriver {
public:
    explicit RawMemsMockImuDriver(const char *model = "ICM-42688-P") : model_(model) {}

    void getCaps(cotbot_imu_caps_t &c) const override {
        std::memset(&c, 0, sizeof(c));
        c.present = true;
        std::snprintf(c.driver, sizeof(c.driver), "raw_mems_i2c");
        std::snprintf(c.model, sizeof(c.model), "%.31s", model_);
        c.axes = 6;
        c.supports_raw = true;
        c.supports_processed = false;
        c.active_mode = COTBOT_IMU_MODE_RAW;
        c.processing_source = COTBOT_IMU_PROC_NONE;
        c.raw_has_accel = c.raw_has_gyro = c.raw_has_temp = true;
        c.max_rate_hz = 1000;
    }

    int setMode(cotbot_imu_data_mode_t mode) override {
        return (mode == COTBOT_IMU_MODE_RAW) ? 0 : -ENOTSUP;
    }

    int readSample(uint64_t now_us, cotbot_imu_sample_t &s) override {
        std::memset(&s, 0, sizeof(s));
        s.timestamp_us = now_us;
        std::snprintf(s.driver, sizeof(s.driver), "raw_mems_i2c");
        std::snprintf(s.model, sizeof(s.model), "%.31s", model_);
        s.data_mode = COTBOT_IMU_MODE_RAW;
        s.processing_source = COTBOT_IMU_PROC_NONE;
        s.has_raw = true;
        s.has_processed = false;
        s.raw.accel_m_s2[2] = 9.81f;
        s.raw.has_temp = true;
        s.raw.temp_c = 29.5f;
        return 0;
    }

private:
    const char *model_;
};

} // namespace cotbot

#endif /* COTBOT_ARD_HAL_INTERFACES_H */
