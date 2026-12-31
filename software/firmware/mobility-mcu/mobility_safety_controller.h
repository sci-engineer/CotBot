// SPDX-License-Identifier: Apache-2.0
// CotBot(TM) v02.00 by sci.engineer(TM) — Author: Mandeep Singh Bhatia (Founder)
// Pure C++17 height-aware Mobility Base & NEMA 23 Scissor Lift safety controller (host-testable + MCU-ready)
// Supports Option 1 (2x ZS-X11H/JYQD Hall BLDC Hub w/ zero-speed reverse interlock & PI loop),
// Option 2 (NEMA 23 + TB6600 3.0:1 geared wheel pods), and Optional Quiet-FOC (ODESC/VESC/ZLAC8015D).

#pragma once

#include <cstdint>

namespace cotbot::mobility {

// Option 1 (Primary BLDC Hub Diff-Drive) CAD-synced constants
constexpr double WHEEL_RADIUS_M = 0.0825;         // Ø165 mm (6"-6.5") 24 V (or 36 V) BLDC hub motor wheels
constexpr double TRACK_WIDTH_M = 0.544;           // 544 mm mid-axle track (DIFF_WHEEL_CENTER_X=272 mm x 2)
constexpr uint32_t HUB_HALL_PULSES_PER_REV = 90;  // 15 pole-pairs x 6 Hall transitions (45 SC rising edges/rev typical)

// Option 2A (Swappable NEMA 23 + 3.125:1 Geared Rocker Diff-Drive) CAD-synced constants
constexpr double N23_WHEEL_RADIUS_M = 0.076;      // Ø152 mm (6") COTS PU/rubber wheels
constexpr double N23_TRACK_WIDTH_M = 0.564;       // 564 mm track (N23_DIFF_WHEEL_CENTER_X=282 mm x 2)
constexpr double N23_WHEEL_GEAR_RATIO = 3.125;    // 3.125:1 (16T : 50T, m=1.5) Profile E PETG-HS spur stage
constexpr uint32_t N23_WHEEL_MICROSTEPS = 8;      // TB6600 1/8 microstep = 5000 steps/wheel rev (~0.095 mm/step!)

// Scissor Lift CAD-synced constants
constexpr double SCISSOR_STROKE_MAX_M = 0.355;    // bed (0.000) -> high_shelf (0.355 m)
constexpr double LEADSCREW_PITCH_M = 0.002;       // TR12x2 self-locking leadscrew
constexpr double LIFT_GEAR_RATIO = 2.5;           // 2.5:1 (16T : 40T, m=1.5) PETG-HS spur stage on NEMA 23
constexpr uint32_t LIFT_MICROSTEPS = 8;           // TB6600 1/8 microstep (1600 steps/motor rev -> 4000 steps/TR12x2 rev)
constexpr uint32_t CMD_WATCHDOG_MS = 500;

// 24 V (8S LiFePO4) Battery Telemetry & Protection Thresholds (INA226 I2C 0x40 or Smart BMS UART)
constexpr double BAT_8S_MIN_V = 20.8;             // 2.60 V/cell hard LVC fault (stops drive to protect cells!)
constexpr double BAT_8S_WARN_V = 22.4;            // 2.80 V/cell low-battery warning (~10% SoC)
constexpr double BAT_8S_FULL_V = 27.2;            // 3.40 V/cell resting 100% LiFePO4 (29.2 V charge peak)
constexpr double BAT_8S_MAX_CURRENT_A = 38.0;     // Software over-current trip (< 40 A contactor / BMS limit)

// Deterministic Base IMU Datum (Bay 1 `mob_tray_imu_bno085` / `mob_tray_imu_universal`)
// Synced 1:1 with `mobility_params.py::MOB_IMU_POS = (0.0, -170.0, 52.0)` mm so swapping IMU boards keeps
// the exact same ROS 2 `base_footprint -> base_imu_link` transform! Use BNO085 6-DOF Game Rotation Vector.
constexpr double MOB_IMU_OFFSET_X_M = 0.000;
constexpr double MOB_IMU_OFFSET_Y_M = -0.170;     // 170 mm forward (-Y) on chassis centerline
constexpr double MOB_IMU_OFFSET_Z_M = 0.052;      // 52 mm above floor Z = 0 (45 deck + 5.4 boss + 1.6 PCB)
constexpr double TILT_WARN_DEG = 4.0;             // Chassis pitch/roll warning threshold (deg)
constexpr double TILT_FAULT_RAISED_DEG = 6.0;     // Hard tip-over interlock when scissor lift > 0.060 m
constexpr double TILT_FAULT_LOW_DEG = 10.0;       // Hard tip-over interlock when collapsed (bed/desk)

struct TiltGuardState {
    double max_tilt_deg = 0.0;
    bool tilt_warn = false;
    bool tilt_fault = false;      // Blocks lift extension & triggers immediate stop when raised/tilted!
};

struct BatteryTelemetry {
    double voltage_v = 0.0;
    double current_a = 0.0;
    double soc_pct = 0.0;
    bool low_voltage_warn = false;
    bool low_voltage_fault = false;
    bool over_current_fault = false;
};

struct SafetyLimits {
    double max_lin_vel_mps;
    double max_lin_accel_mps2;
    double max_ang_vel_rps;
};

struct WheelTargets {
    double left_rad_s;
    double right_rad_s;
    double clamped_v_mps;
    double clamped_w_rps;
};

struct BldcPidConfig {
    double kp = 0.08;                 // Proportional gain (duty / (rad/s))
    double ki = 0.25;                 // Integral gain (duty / rad)
    double kff = 0.045;               // Feed-forward gain (duty / (rad/s))
    double min_pwm_deadband = 0.14;   // Minimum duty overcoming hub stiction on ZS-X11H / JYQD
    double max_pwm = 0.85;            // Safety PWM ceiling (prevents harsh surge)
    double zero_cmd_rad_s = 0.05;     // Command deadband below which driver disables cleanly
    double reverse_stop_rad_s = 0.35; // Max |measured_rad_s| allowed before flipping ZS-X11H ZF pin!
};

struct BldcChannelState {
    double integral = 0.0;
    bool dir_reverse = false;
};

struct BldcWheelCommand {
    double pwm_duty = 0.0;            // [0.0 .. 1.0] mapped to VR PWM / filtered 0-5 V
    bool dir_reverse = false;         // Safe zero-speed-interlocked level for ZF pin
    bool enable = false;              // Level for EL pin (false on E-Stop, idle, or reverse coast-down)
    bool waiting_for_zero = false;    // True while coasting to zero before flipping ZF direction
};

struct OdometryState {
    double x_m = 0.0;
    double y_m = 0.0;
    double yaw_rad = 0.0;
    double vx_mps = 0.0;
    double wz_rps = 0.0;
};

class MobilitySafetyController {
  public:
    static SafetyLimits limits_for_lift(double lift_height_m);

    static double pulses_to_rad(int32_t signed_pulses, uint32_t pulses_per_rev = HUB_HALL_PULSES_PER_REV);
    static double nema23_wheel_step_hz(double wheel_rad_s);
    static BatteryTelemetry evaluate_battery(double voltage_v, double current_a);
    static TiltGuardState evaluate_chassis_tilt(double pitch_deg, double roll_deg, double lift_height_m);

    // Closed-loop PI velocity + zero-speed-interlocked ZF direction control for ZS-X11H / JYQD drivers.
    static BldcWheelCommand compute_bldc_channel(
        double target_rad_s,
        double measured_rad_s,
        double dt_s,
        bool estop_active,
        BldcChannelState& state,
        const BldcPidConfig& cfg = BldcPidConfig{});

    WheelTargets compute_wheels(
        double req_v_mps,
        double req_w_rps,
        double lift_height_m,
        double dt_s,
        bool estop_active,
        bool watchdog_expired,
        double wheel_radius_m = WHEEL_RADIUS_M,
        double track_width_m = TRACK_WIDTH_M);

    double compute_lift_velocity(
        double target_height_m,
        double current_height_m,
        bool lim_low_hit,
        bool lim_high_hit,
        bool estop_active) const;

    void integrate_odometry(
        double dl_rad,
        double dr_rad,
        double dt_s,
        double wheel_radius_m = WHEEL_RADIUS_M,
        double track_width_m = TRACK_WIDTH_M);

    const OdometryState& odom() const { return odom_; }
    double current_v_mps() const { return prev_v_mps_; }

  private:
    double prev_v_mps_ = 0.0;
    OdometryState odom_{};
};

}  // namespace cotbot::mobility
