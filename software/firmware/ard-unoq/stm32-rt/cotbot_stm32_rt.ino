// SPDX-License-Identifier: Apache-2.0
// Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
/**
 * @file cotbot_stm32_rt.ino
 * @brief CotBot ard-mod STM32U585 Real-Time Coprocessor Firmware (Phase 1 Bring-Up).
 *
 * Runs on Arduino UNO Q STM32U585 (Zephyr/Arduino core) and bridges to Qualcomm QRB2210 Linux
 * over the internal `arduino-router` (`Arduino_RPClite` / `Bridge` on LPUART1 <-> ttyHS1).
 */

#include <Arduino.h>
#include <Wire.h>
#include "ard_pins.h"
#include "rt_controller.h"

/* Uncomment when compiling with official Arduino UNO Q Board Support Package (Arduino_RouterBridge):
 * #include <Arduino_RouterBridge.h>
 */

static cotbot::RtController g_rt;
static uint32_t g_last_loop_ms = 0;

void setup() {
    g_rt.init(COTBOT_WATCHDOG_DEFAULT_MS);

    /* Phase 2 hardware bring-up hooks:
     * - Serial1.begin(COTBOT_SERVO_BAUD_RATE);  // USART1 PB6/PB7 -> TXS0102 -> ST3215-HS
     * - Wire1.begin();                          // I2C4 Qwiic PD13/PD12 -> BNO085 + VL53L5CX
     * - Serial3.begin(115200);                  // USART3 PD8/PD9 -> HLK-LD2420 radar
     * - FDCAN1 init on PA12/PA11 (D4/D5)        // CAN-FD fieldbus to Base/Plinth/J7
     * - SAI1_Block_A DMA on PE4/PE5/PE6         // Dual INMP441 stereo I2S mics
     *
     * Bridge.begin();
     * Bridge.provide("head.heartbeat", [](uint32_t timeout_ms) {
     *     g_rt.feedWatchdog(millis(), timeout_ms);
     *     return true;
     * });
     * Bridge.provide("motion.target", [](float pan, float tilt, float vel, float acc) {
     *     g_rt.feedWatchdog(millis(), 0);
     *     g_rt.setTarget(pan, tilt, vel, acc);
     *     return true;
     * });
     * Bridge.provide("motion.stop", []() { g_rt.stop(); return true; });
     */
    g_last_loop_ms = millis();
}

void loop() {
    const uint32_t now = millis();
    if (now - g_last_loop_ms >= 5U) { /* 200 Hz deterministic RT loop */
        g_last_loop_ms = now;
        g_rt.step(now);
        /* Phase 2: write clamped pan/tilt ticks via USART1 & publish IMU/ToF/radar frames */
    }
}
