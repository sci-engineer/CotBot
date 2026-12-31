// SPDX-License-Identifier: Apache-2.0
// CotBot(TM) v02.00 by sci.engineer(TM) — Author: Mandeep Singh Bhatia (Founder)
// Multi-board pin map for Mobility Base & Scissor Lift Control MCU (`MOB-004`):
//   1 = Primary Default: STM32 Nucleo-G474RE / Nucleo-G431RB (100% pin-compatible MB1367!) + TJA1051T/3 CAN-FD
//   2 = Optional Drop-In: Arduino UNO R4 WiFi (RA4M1 5 V logic, CAN 2.0B on D10/D13 + 3.3 V Qwiic Wire1!)
//   3 = Optional Budget:  ESP32-S3-DevKitC-1 (TWAI CAN 2.0B + SN65HVD230 / TJA1051T/3)
//
// Shared I2C Bus Devices (zero address collision!):
//   - 0x40: INA226 0-36 V / 50 A (75 mV shunt) 24 V 8S LiFePO4 Battery Monitor (or use Smart BMS UART!)
//   - 0x29: Optional ST VL53L4CD horizontal crossbeam scissor-lift height ToF (35-177 mm, 1 mm res)
//   - 0x30 / 0x31: Optional Front & Rear 35-deg downward VL53L5CX 8x8 cliff/pothole/low-obstacle ToF imagers
//                  (remapped from default 0x29 at boot via LPn pins PC4/PC5, OR behind a $3 TCA9548A @ 0x70!)
//   - 0x4A: Base BNO085 9-DOF IMU on deterministic Bay 1 datum (0.000, -0.170, +0.052) m (alt 0x4B; use 6-DOF Game Rotation Vector!)

#pragma once

#include <stdint.h>

#define COTBOT_MCU_NUCLEO_G4    1
#define COTBOT_MCU_UNO_R4_WIFI  2
#define COTBOT_MCU_ESP32_S3     3

#ifndef COTBOT_MOBILITY_MCU_BOARD
#define COTBOT_MOBILITY_MCU_BOARD COTBOT_MCU_NUCLEO_G4
#endif

namespace cotbot::mobility {

// Shared I2C Device Addresses (INA226 Battery Monitor + BNO085 Base IMU + Optional Scissor & Cliff ToFs)
constexpr uint8_t I2C_ADDR_INA226 = 0x40;          // 0-36 V / 50 A shunt 8S LiFePO4 monitor (A0=GND, A1=GND)
constexpr uint8_t I2C_ADDR_VL53L4CD = 0x29;        // Optional ST VL53L4CD scissor-lift horizontal height ToF
constexpr uint8_t I2C_ADDR_CLIFF_TOF_FRONT = 0x30; // Optional Front 35-deg VL53L5CX 8x8 cliff/obstacle ToF (remapped via LPn)
constexpr uint8_t I2C_ADDR_CLIFF_TOF_REAR = 0x31;  // Optional Rear 35-deg VL53L5CX 8x8 cliff/obstacle ToF (remapped via LPn)
constexpr uint8_t I2C_ADDR_TCA9548A_OPT = 0x70;    // Optional $3 Qwiic I2C mux alt (Ch0 Front, Ch1 Rear, Ch2 Scissor ToF)
constexpr uint8_t I2C_ADDR_BNO085 = 0x4A;          // Base BNO085 IMU on deterministic Bay 1 (0, -0.170, +0.052) m (alt 0x4B)

#if COTBOT_MOBILITY_MCU_BOARD == COTBOT_MCU_NUCLEO_G4
// =================================================================================================
// PRIMARY DEFAULT: STM32 Nucleo-G474RE / Nucleo-G431RB (MB1367 — 100% pin-compatible drop-ins!)
// Portable rule: Uses ONLY FDCAN1 + I2C3 + USART3 + TIM1/TIM2/TIM3/TIM4 (identical on G431 & G474!)
// All digital pins below are 5 V-tolerant (FT) for direct ZS-X11H SC pulse & TB6600 open-drain use.
// =================================================================================================
// FDCAN1 -> External TJA1051T/3 (3.3 V VIO) CAN-FD Transceiver (Arduino D14/D15, Morpho CN7-5/CN7-3)
#define PIN_CAN_TX         PB9   // D14 — FDCAN1_TX (AF9) -> TJA1051 TXD (5 Mbps CAN-FD or 1 Mbps CAN 2.0B)
#define PIN_CAN_RX         PB8   // D15 — FDCAN1_RX (AF9) -> TJA1051 RXD

// I2C3 -> Shared Sensor & Battery Monitor Bus (Morpho CN10-2 / CN10-1; zero conflict w/ FDCAN1!)
#define PIN_I2C_SCL        PC8   // CN10-2 — I2C3_SCL (AF4) -> INA226 (0x40) + BNO085 (0x4A) + opt. VL53L4CD (0x29)
#define PIN_I2C_SDA        PC9   // CN10-1 — I2C3_SDA (AF4)

// USART3 -> Smart BMS UART (JK/Daly/JBD 8S LiFePO4) OR Optional Quiet-FOC UART (ODESC/VESC)
#define PIN_AUX_UART_TX    PC10  // CN7-1  — USART3_TX
#define PIN_AUX_UART_RX    PC11  // CN7-2  — USART3_RX

// Option 1 (Primary): 2x ZS-X11H (6-60 V 400 W) / JYQD (12-36 V 500 W) Hall BLDC Hub Drivers
// Option 2A (Swappable): 2x TB6600 NEMA 23 3.125:1 Geared Rocker Pods (reuses L/R pins!)
#define PIN_L_VR_PWM       PA8   // D7  — TIM1_CH1 PWM (or Option 2A Left TB6600 PUL)
#define PIN_L_ZF_DIR       PB10  // D6  — Left ZF reverse (zero-speed interlocked; or Option 2A Left DIR)
#define PIN_L_EL_EN        PB4   // D5  — Left EL enable (or Option 2A Left ENA)
#define PIN_L_SC_PULSE     PA10  // D2  — Left SC Hall speed pulse EXTI (5 V-tolerant!)

#define PIN_R_VR_PWM       PB3   // D3  — TIM2_CH2 PWM (or Option 2A Right TB6600 PUL)
#define PIN_R_ZF_DIR       PB5   // D4  — Right ZF reverse (zero-speed interlocked; or Option 2A Right DIR)
#define PIN_R_EL_EN        PA9   // D8  — Right EL enable (or Option 2A Right ENA)
#define PIN_R_SC_PULSE     PC7   // D9  — Right SC Hall speed pulse EXTI (5 V-tolerant!)

// Option 2B Extra Channels (Swappable 4WD Omni: Rear Left & Rear Right TB6600 on Morpho headers)
#define PIN_RL_STEP        PB6   // D10 — TIM4_CH1 (Rear-Left TB6600 PUL)
#define PIN_RL_DIR         PA7   // D11 — Rear-Left DIR
#define PIN_RR_STEP        PA6   // D12 — TIM3_CH1 (Rear-Right TB6600 PUL)
#define PIN_RR_DIR         PA5   // D13 — Rear-Right DIR (shared EN w/ L/R)

// Motorized Double-X Scissor Lift (NEMA 23 + TB6600 + 2.5:1 16T:40T Spur Gears + TR12x2)
#define PIN_LIFT_STEP      PA0   // A0  — TIM2_CH1 (TB6600 PUL+, 1/8 microstep = 2000 steps/mm leadscrew)
#define PIN_LIFT_DIR       PA1   // A1  — TB6600 DIR+
#define PIN_LIFT_EN        PA4   // A2  — TB6600 ENA+ (active-LOW; de-energize at rest -> TR12x2 self-locks!)
#define PIN_LIFT_LIM_LOW   PB0   // A3  — Active-LOW NC KW12 lower end-stop (bed, 0.000 m)
#define PIN_LIFT_LIM_HIGH  PC1   // A4  — Active-LOW NC KW12 upper end-stop (high_shelf, 0.355 m)

// Hardware Safety, Fan, Optional Cliff ToF LPn & Backup ADC
#define PIN_ESTOP_SENSE         PC0   // A5     — Active-LOW monitor of physical rear-wing NC E-Stop loop
#define PIN_ESTOP_RELAY_EN      PC2   // CN7-35 — Enables 24 V 80 A JD2912 main E-Stop safety relay coil
#define PIN_FAN_PWM             PC6   // CN10-4 — Optional 24 V 80 mm front intake fan PWM
#define PIN_BAT_24V_ADC         PC3   // CN7-37 — Optional backup resistive divider ADC (primary: INA226 I2C!)
#define PIN_CLIFF_TOF_FRONT_LPN PC4   // CN10-34 — Opt. Front VL53L5CX LPn (boot-time remap 0x29 -> 0x30; or use TCA9548A 0x70!)
#define PIN_CLIFF_TOF_REAR_LPN  PC5   // CN10-6  — Opt. Rear  VL53L5CX LPn (boot-time remap 0x29 -> 0x31; or use TCA9548A 0x70!)

#elif COTBOT_MOBILITY_MCU_BOARD == COTBOT_MCU_UNO_R4_WIFI
// =================================================================================================
// OPTIONAL DROP-IN: Arduino UNO R4 WiFi (Renesas RA4M1, native 5 V logic, 8 mA/pin max)
// - Built-in CAN 2.0B (1 Mbps; NOT CAN-FD) on D10 (CANTX0) & D13 (CANRX0) -> TJA1051T/3 (5 V VIO!)
// - Dedicated 3.3 V Qwiic JST-SH I2C (`Wire1`, ZERO header pins used!) -> BNO085 (0x4A) + INA226 (0x40) + VL53L4CD (0x29)
// - Hardware Serial1 (D0/D1) stays FREE for Smart BMS UART or optional FOC UART!
// - Fits Option 1 (2x ZS-X11H), Option 2A (2x TB6600), AND Option 2B (4WD Omni w/ shared EN)!
// =================================================================================================
constexpr int PIN_CAN_TX = 10;         // D10 — CANTX0 -> TJA1051 TXD (NOTE: UNO R4 Minima uses D4/D5!)
constexpr int PIN_CAN_RX = 13;         // D13 — CANRX0 -> TJA1051 RXD
// I2C: Use `Wire1` (3.3 V Qwiic connector -> BNO085 0x4A + INA226 0x40 + opt. VL53L4CD 0x29; for dual
//      Front/Rear VL53L5CX cliff ToFs on UNO R4 WiFi, drop a $3 TCA9548A Qwiic mux @ 0x70 -> 0 extra GPIOs!)
// Aux UART: Use `Serial1` on D0 (RX) / D1 (TX) for Smart BMS UART or optional FOC UART!

constexpr int PIN_L_VR_PWM = 3;        // D3  (PWM) — Left ZS-X11H VR (or Option 2A Left TB6600 PUL)
constexpr int PIN_L_ZF_DIR = 7;        // D7  — Left ZF reverse (or Option 2A Left DIR)
constexpr int PIN_L_EL_EN = 8;         // D8  — Left EL enable (or Option 2A/2B shared wheel ENA)
constexpr int PIN_L_SC_PULSE = 2;      // D2  (EXTI) — Left SC pulse (or Option 2B RL_STEP)

constexpr int PIN_R_VR_PWM = 6;        // D6  (PWM) — Right ZS-X11H VR (or Option 2A Right TB6600 PUL)
constexpr int PIN_R_ZF_DIR = 9;        // D9  — Right ZF reverse (or Option 2A Right DIR)
constexpr int PIN_R_EL_EN = 12;        // D12 — Right EL enable (or Option 2B RL_DIR)
constexpr int PIN_R_SC_PULSE = 4;      // D4  (EXTI) — Right SC pulse (or Option 2B RR_STEP)

constexpr int PIN_LIFT_STEP = 11;      // D11 (PWM/timer) — Scissor lift TB6600 PUL+
constexpr int PIN_LIFT_DIR = A0;       // A0  — Scissor lift TB6600 DIR+
constexpr int PIN_LIFT_EN = A1;        // A1  — Scissor lift TB6600 ENA+ (active-LOW)
constexpr int PIN_LIFT_LIM_LOW = A2;   // A2  — Lower KW12 NC limit switch
constexpr int PIN_LIFT_LIM_HIGH = A3;  // A3  — Upper KW12 NC limit switch

constexpr int PIN_ESTOP_SENSE = A4;    // A4  — Rear NC E-Stop sense (INPUT_PULLUP)
constexpr int PIN_ESTOP_RELAY_EN = A5; // A5  — 24 V 40 A E-Stop contactor enable (drive via transistor/MOSFET!)
constexpr int PIN_FAN_PWM = 5;         // D5  (PWM) — Optional 80 mm intake fan (or Option 2B RR_DIR)

#else
// =================================================================================================
// OPTIONAL BUDGET: ESP32-S3-DevKitC-1 (N8R8/N16R8, ~36 usable 3.3 V GPIOs, TWAI CAN 2.0B 1 Mbps)
// =================================================================================================
constexpr int PIN_L_VR_PWM = 4;
constexpr int PIN_L_ZF_DIR = 5;
constexpr int PIN_L_EL_EN = 6;
constexpr int PIN_L_SC_PULSE = 7;      // Add 1 kOhm / 2 kOhm divider if ZS-X11H SC pulls to 5 V!

constexpr int PIN_R_VR_PWM = 15;
constexpr int PIN_R_ZF_DIR = 16;
constexpr int PIN_R_EL_EN = 17;
constexpr int PIN_R_SC_PULSE = 18;

constexpr int PIN_CAN_TX = 10;         // TWAI_TX -> SN65HVD230 / TJA1051T/3 (3.3 V)
constexpr int PIN_CAN_RX = 11;         // TWAI_RX
constexpr int PIN_I2C_SDA = 8;         // Shared I2C -> INA226 (0x40) + opt. VL53L4CD (0x29)
constexpr int PIN_I2C_SCL = 9;
constexpr int PIN_AUX_UART_TX = 12;    // Smart BMS UART or optional FOC UART
constexpr int PIN_AUX_UART_RX = 13;

constexpr int PIN_LIFT_STEP = 21;
constexpr int PIN_LIFT_DIR = 38;
constexpr int PIN_LIFT_EN = 39;
constexpr int PIN_LIFT_LIM_LOW = 40;
constexpr int PIN_LIFT_LIM_HIGH = 41;

constexpr int PIN_ESTOP_SENSE = 42;
constexpr int PIN_ESTOP_RELAY_EN = 2;
constexpr int PIN_BAT_24V_ADC = 1;
constexpr int PIN_CLIFF_TOF_FRONT_LPN = 14; // Opt. Front VL53L5CX LPn -> remap 0x30
constexpr int PIN_CLIFF_TOF_REAR_LPN = 47;  // Opt. Rear  VL53L5CX LPn -> remap 0x31
#endif

// Option 2A alias (NEMA 23 + TB6600 reuses L/R drive channels cleanly across all 3 boards!)
#define PIN_L_STEP PIN_L_VR_PWM
#define PIN_L_DIR  PIN_L_ZF_DIR
#define PIN_L_EN   PIN_L_EL_EN
#define PIN_R_STEP PIN_R_VR_PWM
#define PIN_R_DIR  PIN_R_ZF_DIR
#define PIN_R_EN   PIN_R_EL_EN

}  // namespace cotbot::mobility
