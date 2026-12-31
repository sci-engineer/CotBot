// SPDX-License-Identifier: Apache-2.0
// Native C++17 unit test suite for CotBot(TM) v02.00 Mobility Base & NEMA 23 Scissor Lift Safety Controller

#include <cassert>
#include <cmath>
#include <iostream>
#include "mobility_safety_controller.h"

using namespace cotbot::mobility;

int main() {
    // 1. Verify height-aware safety envelope tiers
    auto l_bed = MobilitySafetyController::limits_for_lift(0.050);
    auto l_kit = MobilitySafetyController::limits_for_lift(0.150);
    auto l_hi = MobilitySafetyController::limits_for_lift(0.300);
    assert(std::abs(l_bed.max_lin_vel_mps - 0.80) < 1e-6);
    assert(std::abs(l_kit.max_lin_vel_mps - 0.40) < 1e-6);
    assert(std::abs(l_hi.max_lin_vel_mps - 0.20) < 1e-6);

    // 2. Verify acceleration ramping & velocity clamping at kitchen height
    MobilitySafetyController ctrl;
    WheelTargets wt{};
    for (int i = 0; i < 40; ++i) {
        wt = ctrl.compute_wheels(1.2, 0.0, 0.150, 0.05, false, false);
    }
    assert(std::abs(wt.clamped_v_mps - 0.40) < 1e-4);
    assert(std::abs(wt.left_rad_s - 0.40 / WHEEL_RADIUS_M) < 1e-4);

    // 3. Verify immediate E-Stop zeroing
    wt = ctrl.compute_wheels(0.4, 0.5, 0.0, 0.05, true, false);
    assert(wt.left_rad_s == 0.0 && wt.right_rad_s == 0.0);

    // 4. Verify scissor lift limit switches & self-locking deadband
    assert(ctrl.compute_lift_velocity(0.150, 0.050, false, false, false) > 0.0);
    assert(ctrl.compute_lift_velocity(0.150, 0.050, false, true, false) == 0.0);
    assert(ctrl.compute_lift_velocity(0.000, 0.050, true, false, false) == 0.0);
    assert(ctrl.compute_lift_velocity(0.150, 0.149, false, false, false) == 0.0);

    // 5. Verify diff-drive odometry integration (1 m forward + 544 mm track in-place turn)
    double rad_for_1m = 1.0 / WHEEL_RADIUS_M;
    ctrl.integrate_odometry(rad_for_1m, rad_for_1m, 2.0);
    assert(std::abs(ctrl.odom().x_m - 1.0) < 1e-6);
    assert(std::abs(ctrl.odom().yaw_rad) < 1e-6);

    // 6. Verify 0.544 m track pure yaw kinematics (w = 1.0 rad/s -> wheel_diff = TRACK_WIDTH_M / WHEEL_RADIUS_M)
    double d_turn = (0.5 * TRACK_WIDTH_M) / WHEEL_RADIUS_M;
    ctrl.integrate_odometry(-d_turn, +d_turn, 1.0);
    assert(std::abs(ctrl.odom().yaw_rad - 1.0) < 1e-6);

    // 7. Option 1 (ZS-X11H / JYQD): closed-loop PI deadband kick-in, tracking & E-Stop reset
    BldcChannelState ch{};
    BldcPidConfig cfg{};
    auto c_fwd = MobilitySafetyController::compute_bldc_channel(4.0, 0.0, 0.02, false, ch, cfg);
    assert(c_fwd.enable && !c_fwd.dir_reverse && !c_fwd.waiting_for_zero);
    assert(c_fwd.pwm_duty >= cfg.min_pwm_deadband && c_fwd.pwm_duty <= cfg.max_pwm);
    auto c_estop = MobilitySafetyController::compute_bldc_channel(4.0, 3.0, 0.02, true, ch, cfg);
    assert(!c_estop.enable && c_estop.pwm_duty == 0.0 && ch.integral == 0.0);

    // 8. Option 1 (ZS-X11H / JYQD): zero-speed reverse interlock protects driver MOSFETs!
    auto c_rev_moving = MobilitySafetyController::compute_bldc_channel(-3.0, 2.5, 0.02, false, ch, cfg);
    assert(!c_rev_moving.enable && c_rev_moving.pwm_duty == 0.0);
    assert(c_rev_moving.waiting_for_zero && !c_rev_moving.dir_reverse);  // Holds old forward ZF while coasting!
    auto c_rev_stopped = MobilitySafetyController::compute_bldc_channel(-3.0, 0.1, 0.02, false, ch, cfg);
    assert(c_rev_stopped.enable && c_rev_stopped.dir_reverse && !c_rev_stopped.waiting_for_zero);
    assert(c_rev_stopped.pwm_duty >= cfg.min_pwm_deadband);

    // 9. Option 1 SC/Hall pulse conversion & Option 2 NEMA 23 3.0:1 step frequency math
    MobilitySafetyController odom_ctrl;
    double one_rev_rad = MobilitySafetyController::pulses_to_rad(static_cast<int32_t>(HUB_HALL_PULSES_PER_REV));
    odom_ctrl.integrate_odometry(one_rev_rad, one_rev_rad, 1.0);
    assert(std::abs(odom_ctrl.odom().x_m - (2.0 * 3.14159265358979323846 * WHEEL_RADIUS_M)) < 1e-6);
    double hz_1rev = MobilitySafetyController::nema23_wheel_step_hz(2.0 * 3.14159265358979323846);
    assert(std::abs(hz_1rev - 5000.0) < 1e-4);  // 3.125:1 (16T:50T) x 1600 steps/rev = 5000 steps/wheel rev!

    // 10. 8S LiFePO4 Battery Telemetry & LVC/Over-Current Faults (INA226 I2C / Smart BMS UART)
    auto bat_ok = MobilitySafetyController::evaluate_battery(25.6, 8.5);
    assert(!bat_ok.low_voltage_warn && !bat_ok.low_voltage_fault && !bat_ok.over_current_fault);
    assert(bat_ok.soc_pct > 70.0 && bat_ok.soc_pct < 80.0);
    auto bat_lvc = MobilitySafetyController::evaluate_battery(20.5, 4.0);
    assert(bat_lvc.low_voltage_warn && bat_lvc.low_voltage_fault);
    auto bat_oc = MobilitySafetyController::evaluate_battery(25.0, 40.0);
    assert(bat_oc.over_current_fault);

    // 11. Deterministic Base BNO085 IMU Datum & Height-Aware Chassis Tilt-Guard Interlock
    assert(std::abs(MOB_IMU_OFFSET_X_M - 0.000) < 1e-9);
    assert(std::abs(MOB_IMU_OFFSET_Y_M - (-0.170)) < 1e-9);
    assert(std::abs(MOB_IMU_OFFSET_Z_M - 0.052) < 1e-9);
    auto tilt_flat = MobilitySafetyController::evaluate_chassis_tilt(1.0, -1.5, 0.150);
    assert(!tilt_flat.tilt_warn && !tilt_flat.tilt_fault);
    auto tilt_warn = MobilitySafetyController::evaluate_chassis_tilt(4.5, 0.0, 0.150);
    assert(tilt_warn.tilt_warn && !tilt_warn.tilt_fault);
    auto tilt_raised_fault = MobilitySafetyController::evaluate_chassis_tilt(5.0, 4.0, 0.150);
    assert(tilt_raised_fault.tilt_warn && tilt_raised_fault.tilt_fault);
    auto tilt_low_ramp = MobilitySafetyController::evaluate_chassis_tilt(7.0, 0.0, 0.020);
    assert(tilt_low_ramp.tilt_warn && !tilt_low_ramp.tilt_fault);
    auto tilt_low_fault = MobilitySafetyController::evaluate_chassis_tilt(10.5, 0.0, 0.020);
    assert(tilt_low_fault.tilt_warn && tilt_low_fault.tilt_fault);

    std::cout << "OK: CotBot v02.00 MobilitySafetyController unit tests passed (11/11, Nucleo-G4/UNO-R4 + BNO085 + INA226 + Option 1/2)!\n";
    return 0;
}
