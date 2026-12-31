// SPDX-License-Identifier: Apache-2.0
// CotBot(TM) v02.00 by sci.engineer(TM) — Author: Mandeep Singh Bhatia (Founder)

#include "mobility_safety_controller.h"

#include <algorithm>
#include <cmath>

namespace cotbot::mobility {

namespace {
constexpr double kTwoPi = 6.28318530717958647692;
}

SafetyLimits MobilitySafetyController::limits_for_lift(double lift_height_m) {
    if (lift_height_m <= 0.060) {
        return {0.80, 1.50, 1.50};  // bed / desk drive envelope
    }
    if (lift_height_m <= 0.180) {
        return {0.40, 0.80, 0.90};  // kitchen counter envelope
    }
    return {0.20, 0.50, 0.50};      // high_shelf envelope (soft-ramp)
}

double MobilitySafetyController::pulses_to_rad(int32_t signed_pulses, uint32_t pulses_per_rev) {
    if (pulses_per_rev == 0) {
        return 0.0;
    }
    return (static_cast<double>(signed_pulses) * kTwoPi) / static_cast<double>(pulses_per_rev);
}

double MobilitySafetyController::nema23_wheel_step_hz(double wheel_rad_s) {
    const double wheel_rev_s = std::abs(wheel_rad_s) / kTwoPi;
    return wheel_rev_s * N23_WHEEL_GEAR_RATIO * (200.0 * static_cast<double>(N23_WHEEL_MICROSTEPS));
}

BatteryTelemetry MobilitySafetyController::evaluate_battery(double voltage_v, double current_a) {
    BatteryTelemetry b{};
    b.voltage_v = voltage_v;
    b.current_a = current_a;
    // Piecewise linear estimate for 8S LiFePO4 (20.8 V = 0%, 27.2 V resting = 100%)
    const double norm = (voltage_v - BAT_8S_MIN_V) / (BAT_8S_FULL_V - BAT_8S_MIN_V);
    b.soc_pct = std::clamp(norm * 100.0, 0.0, 100.0);
    b.low_voltage_warn = (voltage_v > 1.0 && voltage_v <= BAT_8S_WARN_V);
    b.low_voltage_fault = (voltage_v > 1.0 && voltage_v <= BAT_8S_MIN_V);
    b.over_current_fault = (std::abs(current_a) >= BAT_8S_MAX_CURRENT_A);
    return b;
}

TiltGuardState MobilitySafetyController::evaluate_chassis_tilt(
    double pitch_deg,
    double roll_deg,
    double lift_height_m) {
    TiltGuardState t{};
    t.max_tilt_deg = std::hypot(pitch_deg, roll_deg);
    const double fault_limit_deg = (lift_height_m > 0.060) ? TILT_FAULT_RAISED_DEG : TILT_FAULT_LOW_DEG;
    t.tilt_warn = (t.max_tilt_deg >= TILT_WARN_DEG);
    t.tilt_fault = (t.max_tilt_deg >= fault_limit_deg);
    return t;
}

BldcWheelCommand MobilitySafetyController::compute_bldc_channel(
    double target_rad_s,
    double measured_rad_s,
    double dt_s,
    bool estop_active,
    BldcChannelState& state,
    const BldcPidConfig& cfg) {
    BldcWheelCommand cmd{};
    if (estop_active || std::abs(target_rad_s) < cfg.zero_cmd_rad_s) {
        state.integral = 0.0;
        cmd.pwm_duty = 0.0;
        cmd.dir_reverse = state.dir_reverse;
        cmd.enable = false;
        cmd.waiting_for_zero = false;
        return cmd;
    }

    const bool want_reverse = (target_rad_s < 0.0);
    // Zero-speed interlock: NEVER toggle ZS-X11H / JYQD ZF direction pin while wheel is still spinning!
    if (want_reverse != state.dir_reverse) {
        if (std::abs(measured_rad_s) > cfg.reverse_stop_rad_s) {
            state.integral = 0.0;
            cmd.pwm_duty = 0.0;
            cmd.dir_reverse = state.dir_reverse;  // Keep previous ZF polarity while coasting down
            cmd.enable = false;
            cmd.waiting_for_zero = true;
            return cmd;
        }
        state.dir_reverse = want_reverse;
        state.integral = 0.0;
    }

    const double target_mag = std::abs(target_rad_s);
    const double meas_mag = std::abs(measured_rad_s);
    const double err = target_mag - meas_mag;
    const double dt = std::max(0.001, dt_s);

    // Closed-loop PI velocity regulation w/ anti-windup + stiction deadband compensation
    state.integral = std::clamp(state.integral + err * dt, -2.0, 2.0);
    const double raw_duty = cfg.min_pwm_deadband + cfg.kff * target_mag + cfg.kp * err + cfg.ki * state.integral;
    cmd.pwm_duty = std::clamp(raw_duty, cfg.min_pwm_deadband, cfg.max_pwm);
    cmd.dir_reverse = state.dir_reverse;
    cmd.enable = true;
    cmd.waiting_for_zero = false;
    return cmd;
}

WheelTargets MobilitySafetyController::compute_wheels(
    double req_v_mps,
    double req_w_rps,
    double lift_height_m,
    double dt_s,
    bool estop_active,
    bool watchdog_expired,
    double wheel_radius_m,
    double track_width_m) {
    if (estop_active) {
        prev_v_mps_ = 0.0;
        return {0.0, 0.0, 0.0, 0.0};
    }

    const SafetyLimits lim = limits_for_lift(lift_height_m);
    const double target_v = watchdog_expired ? 0.0 : std::clamp(req_v_mps, -lim.max_lin_vel_mps, lim.max_lin_vel_mps);
    const double target_w = watchdog_expired ? 0.0 : std::clamp(req_w_rps, -lim.max_ang_vel_rps, lim.max_ang_vel_rps);

    // Rate-limit linear acceleration & braking deceleration to guarantee tip-over safety margin!
    const double max_dv = lim.max_lin_accel_mps2 * std::max(0.001, dt_s);
    const double dv = std::clamp(target_v - prev_v_mps_, -max_dv, max_dv);
    const double v = prev_v_mps_ + dv;
    prev_v_mps_ = v;

    const double v_left = v - 0.5 * track_width_m * target_w;
    const double v_right = v + 0.5 * track_width_m * target_w;
    return {v_left / wheel_radius_m, v_right / wheel_radius_m, v, target_w};
}

double MobilitySafetyController::compute_lift_velocity(
    double target_height_m,
    double current_height_m,
    bool lim_low_hit,
    bool lim_high_hit,
    bool estop_active) const {
    if (estop_active) {
        return 0.0;
    }
    const double clamped_target = std::clamp(target_height_m, 0.0, SCISSOR_STROKE_MAX_M);
    const double err = clamped_target - current_height_m;
    if (std::abs(err) < 0.0015) {
        return 0.0;  // 1.5 mm deadband (TR12x2 is unconditionally self-locking!)
    }
    if (err < 0.0 && lim_low_hit) {
        return 0.0;
    }
    if (err > 0.0 && lim_high_hit) {
        return 0.0;
    }
    // Proportional velocity command capped at 0.015 m/s (~15 mm/s, bed->kitchen in ~10-11.5 s)
    return std::clamp(err * 1.5, -0.015, 0.015);
}

void MobilitySafetyController::integrate_odometry(
    double dl_rad,
    double dr_rad,
    double dt_s,
    double wheel_radius_m,
    double track_width_m) {
    const double ds_l = dl_rad * wheel_radius_m;
    const double ds_r = dr_rad * wheel_radius_m;
    const double ds = 0.5 * (ds_l + ds_r);
    const double dyaw = (ds_r - ds_l) / track_width_m;
    const double mid_yaw = odom_.yaw_rad + 0.5 * dyaw;

    odom_.x_m += ds * std::cos(mid_yaw);
    odom_.y_m += ds * std::sin(mid_yaw);
    odom_.yaw_rad += dyaw;
    if (dt_s > 1e-6) {
        odom_.vx_mps = ds / dt_s;
        odom_.wz_rps = dyaw / dt_s;
    }
}

}  // namespace cotbot::mobility
