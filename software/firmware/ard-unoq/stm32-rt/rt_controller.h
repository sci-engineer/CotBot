// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/**
 * @file rt_controller.h
 * @brief Hardware-abstracted real-time motion/safety/sensor controller for STM32U585.
 */

#ifndef COTBOT_ARD_RT_CONTROLLER_H
#define COTBOT_ARD_RT_CONTROLLER_H

#include <stdint.h>
#include "hal_interfaces.h"
#include "protocol_constants.h"

namespace cotbot {

struct RtMotionState {
    cotbot_motion_mode_t mode;
    float pan_deg;
    float tilt_deg;
    float target_pan_deg;
    float target_tilt_deg;
    float max_vel_deg_s;
    float acc_deg_s2;
    float bus_voltage_v;
    bool  moving;
};

struct RtSensorFrame {
    uint64_t            timestamp_us;
    cotbot_imu_sample_t imu;
    uint16_t            tof_mm[64];
    bool                radar_present;
    float               radar_distance_cm;
    uint16_t            radar_energy;
};

class RtController {
public:
    void init(uint32_t watchdog_ms = COTBOT_WATCHDOG_DEFAULT_MS,
              IImuDriver *imu_driver = nullptr,
              IActuatorDriver *actuator_driver = nullptr);
    void setImuDriver(IImuDriver *imu_driver);
    void getImuCaps(cotbot_imu_caps_t &out) const;
    int  setImuMode(cotbot_imu_data_mode_t mode);

    void feedWatchdog(uint32_t now_ms, uint32_t new_timeout_ms = 0);
    void setTarget(float pan_deg, float tilt_deg, float max_vel_deg_s, float acc_deg_s2);
    void setMode(cotbot_motion_mode_t mode);
    void stop();
    void step(uint32_t now_ms);

    const RtMotionState &motion() const { return motion_; }
    const RtSensorFrame &sensors() const { return sensors_; }
    cotbot_watchdog_state_t watchdogState() const { return wd_.state; }

private:
    cotbot_watchdog_t   wd_{};
    RtMotionState       motion_{};
    RtSensorFrame       sensors_{};
    uint32_t            last_step_ms_{0};
    Bno085MockImuDriver default_imu_{};
    IImuDriver         *imu_drv_{nullptr};
    IActuatorDriver    *act_drv_{nullptr};
};

} // namespace cotbot

#endif /* COTBOT_ARD_RT_CONTROLLER_H */
