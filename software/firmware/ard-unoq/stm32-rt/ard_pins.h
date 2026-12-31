// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/**
 * @file ard_pins.h
 * @brief Verified Arduino UNO Q (STM32U585) + Breakout Carrier (ASX00085) pin map.
 *        Cross-checked against docs/ard-mod/electrical_assembly.md & design/circuit.md.
 */

#ifndef COTBOT_ARD_STM32_PINS_H
#define COTBOT_ARD_STM32_PINS_H

#define COTBOT_ARD_MCU_FW_VERSION   "0.1.0-phase1"
#define COTBOT_ARD_HW_REVISION      "rev1"
#define COTBOT_ARD_BOARD_MODEL      "Arduino-UNO-Q+Media+Breakout"

/* ST3215-HS Servo Bus on USART1 (via TXS0102 3.3V <-> 5V shifter) */
#define COTBOT_ARD_PIN_SERVO_TX     "PB6_D1"
#define COTBOT_ARD_PIN_SERVO_RX     "PB7_D0"

/* FDCAN1 Fieldbus (MCP2562FD / TJA1051T/3 -> Base/Plinth/Mobile Base J7) */
#define COTBOT_ARD_PIN_CAN_TX       "PA12_D4"
#define COTBOT_ARD_PIN_CAN_RX       "PA11_D5"

/* Qwiic I2C4 (Wire1: PD13 SDA, PD12 SCL -> BNO085 0x4A + VL53L5CX 0x29; PU jumpers cut!) */
#define COTBOT_ARD_I2C_ADDR_VL53L5CX 0x29
#define COTBOT_ARD_I2C_ADDR_BNO085   0x4A

/* HLK-LD2420 24 GHz Radar on USART3 (Breakout J15) */
#define COTBOT_ARD_PIN_RADAR_TX     "PD8_J15_21"
#define COTBOT_ARD_PIN_RADAR_RX     "PD9_J15_17"
#define COTBOT_ARD_PIN_RADAR_OT2    "PE7_J15_12"

/* Stereo INMP441 MEMS Mics on SAI1_Block_A (AF13, 3.3V ONLY, 84 mm chin baseline) */
#define COTBOT_ARD_PIN_MIC_SCK      "PE5_J15_8"
#define COTBOT_ARD_PIN_MIC_WS       "PE4_J15_9"
#define COTBOT_ARD_PIN_MIC_SD       "PE6_J15_10"

#endif /* COTBOT_ARD_STM32_PINS_H */
