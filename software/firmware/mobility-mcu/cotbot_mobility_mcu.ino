// SPDX-License-Identifier: Apache-2.0
// CotBot(TM) v02.00 by sci.engineer(TM) — Author: Mandeep Singh Bhatia (Founder)
// Arduino / PlatformIO sketch wrapping MobilitySafetyController for:
//   - Primary MCU:  STM32 Nucleo-G474RE / Nucleo-G431RB (FDCAN1 + TJA1051T/3 CAN-FD + I2C3 BNO085/INA226/VL53L4CD)
//   - Optional MCU: Arduino UNO R4 WiFi (CAN 2.0B D10/D13 + TJA1051 + 3.3 V Qwiic Wire1 BNO085/INA226/VL53L4CD)
//   - Base IMU:     BNO085 (I2C 0x4A, 6-DOF Game Rotation Vector) on deterministic Bay 1 (0.000, -0.170, +0.052) m!
//   - Option 1 (Primary Default): 2x ZS-X11H (6-60 V 400 W) / JYQD (12-36 V 500 W) BLDC Hub Drivers
//   - Option 2 (Swappable Zero-Hub): 2x NEMA 23 + TB6600 (3.125:1 16T:50T Spur Geared Rocker Pods)
//   - Optional Quiet-FOC Upgrade: 1x ODESC 3.6 Dual / 2x ODESC v4.2 / MKS XDrive / Dual VESC / Hoverboard FOC / ZLAC8015D
// Serial JSON line protocol (115200 baud) / Linux SocketCAN CAN-FD 64-byte binary frame:
//   Host -> MCU: {"cmd":"vel","v":0.25,"w":0.0}  or  {"cmd":"lift","h":0.150}
//   MCU -> Host: {"x":0.0,"y":0.0,"yaw":0.0,"vx":0.0,"wz":0.0,"pitch":0.0,"roll":0.0,"lift_m":0.050,"bat_v":25.6,"bat_a":3.2,"estop":0}

#include <Arduino.h>
#include <Wire.h>
#include "cotbot_mobility_pins.h"
#include "mobility_safety_controller.h"

#ifndef IRAM_ATTR
#define IRAM_ATTR
#endif

// Select exactly ONE wheel-drive mode:
//   0 = Option 1 (Primary Default): 2x ZS-X11H / JYQD Hall BLDC Hub Drivers (VR PWM + ZF + EL + SC)
//   1 = Option 2 (Swappable Zero-Hub): 2x NEMA 23 + TB6600 (3.125:1 16T:50T Geared Rocker Pods)
//   2 = Optional Quiet-FOC Upgrade: ODESC / VESC / MKS XDrive UART ASCII velocity commands
#ifndef COTBOT_DRIVE_MODE
#define COTBOT_DRIVE_MODE 0
#endif

using namespace cotbot::mobility;

static MobilitySafetyController g_ctrl;
static BldcChannelState g_left_ch;
static BldcChannelState g_right_ch;
static volatile uint32_t g_left_pulses = 0;
static volatile uint32_t g_right_pulses = 0;

static double g_req_v = 0.0;
static double g_req_w = 0.0;
static double g_lift_target_m = 0.0;
static double g_lift_cur_m = 0.0;
static uint32_t g_last_cmd_ms = 0;
static uint32_t g_last_loop_ms = 0;

static void IRAM_ATTR on_left_pulse() { g_left_pulses++; }
static void IRAM_ATTR on_right_pulse() { g_right_pulses++; }

void setup() {
    Serial.begin(115200);

#if COTBOT_DRIVE_MODE == 0
    pinMode(PIN_L_VR_PWM, OUTPUT);
    pinMode(PIN_L_ZF_DIR, OUTPUT);
    pinMode(PIN_L_EL_EN, OUTPUT);
    pinMode(PIN_L_SC_PULSE, INPUT_PULLUP);
    pinMode(PIN_R_VR_PWM, OUTPUT);
    pinMode(PIN_R_ZF_DIR, OUTPUT);
    pinMode(PIN_R_EL_EN, OUTPUT);
    pinMode(PIN_R_SC_PULSE, INPUT_PULLUP);
    digitalWrite(PIN_L_EL_EN, LOW);
    digitalWrite(PIN_R_EL_EN, LOW);
    analogWrite(PIN_L_VR_PWM, 0);
    analogWrite(PIN_R_VR_PWM, 0);
    attachInterrupt(digitalPinToInterrupt(PIN_L_SC_PULSE), on_left_pulse, CHANGE);
    attachInterrupt(digitalPinToInterrupt(PIN_R_SC_PULSE), on_right_pulse, CHANGE);
#elif COTBOT_DRIVE_MODE == 1
    pinMode(PIN_L_STEP, OUTPUT);
    pinMode(PIN_L_DIR, OUTPUT);
    pinMode(PIN_L_EN, OUTPUT);
    pinMode(PIN_R_STEP, OUTPUT);
    pinMode(PIN_R_DIR, OUTPUT);
    pinMode(PIN_R_EN, OUTPUT);
    digitalWrite(PIN_L_EN, HIGH);  // Active-LOW TB6600 enable -> disabled at boot
    digitalWrite(PIN_R_EN, HIGH);
#else
    Serial1.begin(115200);  // Optional quiet-FOC UART link (ODESC / VESC / MKS XDrive)
#endif

    pinMode(PIN_LIFT_STEP, OUTPUT);
    pinMode(PIN_LIFT_DIR, OUTPUT);
    pinMode(PIN_LIFT_EN, OUTPUT);
    digitalWrite(PIN_LIFT_EN, HIGH);  // Disable NEMA 23 holding current at boot (TR12x2 self-locks!)
    pinMode(PIN_LIFT_LIM_LOW, INPUT_PULLUP);
    pinMode(PIN_LIFT_LIM_HIGH, INPUT_PULLUP);
    pinMode(PIN_ESTOP_SENSE, INPUT_PULLUP);
    pinMode(PIN_ESTOP_RELAY_EN, OUTPUT);
    digitalWrite(PIN_ESTOP_RELAY_EN, LOW);
    g_last_loop_ms = millis();
}

void loop() {
    const uint32_t now = millis();
    if (now - g_last_loop_ms < 20) {
        return;  // 50 Hz deterministic control loop
    }
    const double dt = (now - g_last_loop_ms) / 1000.0;
    g_last_loop_ms = now;

    const bool estop = (digitalRead(PIN_ESTOP_SENSE) == LOW);
    const bool lim_lo = (digitalRead(PIN_LIFT_LIM_LOW) == LOW);
    const bool lim_hi = (digitalRead(PIN_LIFT_LIM_HIGH) == LOW);
    const bool wd_expired = (now - g_last_cmd_ms) > CMD_WATCHDOG_MS;

    digitalWrite(PIN_ESTOP_RELAY_EN, estop ? LOW : HIGH);

#if COTBOT_DRIVE_MODE == 1
    const double wheel_r = N23_WHEEL_RADIUS_M;
    const double track_w = N23_TRACK_WIDTH_M;
#else
    const double wheel_r = WHEEL_RADIUS_M;
    const double track_w = TRACK_WIDTH_M;
#endif

    const WheelTargets wt = g_ctrl.compute_wheels(g_req_v, g_req_w, g_lift_cur_m, dt, estop, wd_expired, wheel_r, track_w);
    const double lift_v = g_ctrl.compute_lift_velocity(g_lift_target_m, g_lift_cur_m, lim_lo, lim_hi, estop);

#if COTBOT_DRIVE_MODE == 0
    noInterrupts();
    const uint32_t l_cnt = g_left_pulses;
    const uint32_t r_cnt = g_right_pulses;
    g_left_pulses = 0;
    g_right_pulses = 0;
    interrupts();

    const int32_t dl_p = g_left_ch.dir_reverse ? -static_cast<int32_t>(l_cnt) : static_cast<int32_t>(l_cnt);
    const int32_t dr_p = g_right_ch.dir_reverse ? -static_cast<int32_t>(r_cnt) : static_cast<int32_t>(r_cnt);
    const double dl_rad = MobilitySafetyController::pulses_to_rad(dl_p);
    const double dr_rad = MobilitySafetyController::pulses_to_rad(dr_p);
    g_ctrl.integrate_odometry(dl_rad, dr_rad, dt, wheel_r, track_w);

    const BldcWheelCommand cl = MobilitySafetyController::compute_bldc_channel(wt.left_rad_s, dl_rad / dt, dt, estop, g_left_ch);
    const BldcWheelCommand cr = MobilitySafetyController::compute_bldc_channel(wt.right_rad_s, dr_rad / dt, dt, estop, g_right_ch);

    digitalWrite(PIN_L_EL_EN, cl.enable ? HIGH : LOW);
    digitalWrite(PIN_L_ZF_DIR, cl.dir_reverse ? HIGH : LOW);
    analogWrite(PIN_L_VR_PWM, static_cast<int>(cl.pwm_duty * 255.0));

    digitalWrite(PIN_R_EL_EN, cr.enable ? HIGH : LOW);
    digitalWrite(PIN_R_ZF_DIR, cr.dir_reverse ? HIGH : LOW);
    analogWrite(PIN_R_VR_PWM, static_cast<int>(cr.pwm_duty * 255.0));
#elif COTBOT_DRIVE_MODE == 1
    // Option 2: Drive left & right TB6600 stepper channels (replace tone() with hardware timer/MCPWM/RMT in production!)
    const bool l_run = !estop && fabs(wt.left_rad_s) > 0.02;
    const bool r_run = !estop && fabs(wt.right_rad_s) > 0.02;
    digitalWrite(PIN_L_EN, l_run ? LOW : HIGH);
    digitalWrite(PIN_L_DIR, wt.left_rad_s >= 0.0 ? HIGH : LOW);
    digitalWrite(PIN_R_EN, r_run ? LOW : HIGH);
    digitalWrite(PIN_R_DIR, wt.right_rad_s >= 0.0 ? HIGH : LOW);
    g_ctrl.integrate_odometry(wt.left_rad_s * dt, wt.right_rad_s * dt, dt, wheel_r, track_w);
#else
    const double left_turns_s = wt.left_rad_s / (2.0 * PI);
    const double right_turns_s = wt.right_rad_s / (2.0 * PI);
    Serial1.print("v 0 ");
    Serial1.println(left_turns_s, 4);
    Serial1.print("v 1 ");
    Serial1.println(right_turns_s, 4);
#endif

    // Drive TB6600 STEP/DIR/EN for NEMA 23 + 2.5:1 spur gear + TR12x2 leadscrew (de-energize when stationary)
    const bool lift_active = fabs(lift_v) > 1e-4;
    digitalWrite(PIN_LIFT_EN, lift_active ? LOW : HIGH);
    digitalWrite(PIN_LIFT_DIR, lift_v >= 0.0 ? HIGH : LOW);
    if (lift_active) {
        const double leadscrew_rps = fabs(lift_v) / LEADSCREW_PITCH_M;
        const double step_hz = leadscrew_rps * LIFT_GEAR_RATIO * (200.0 * LIFT_MICROSTEPS);
        tone(PIN_LIFT_STEP, (unsigned int)constrain(step_hz, 50.0, 12000.0));
    } else {
        noTone(PIN_LIFT_STEP);
    }
}
