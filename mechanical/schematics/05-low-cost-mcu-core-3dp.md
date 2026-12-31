# Schematic 05 — Low-Cost 100% 3DP `ESP32-P4` Core (`mcu_core`)

**Applies to:** Config 4 (`mcu_core`, standalone subproject in [Walkthrough 05 — Low-Cost 3DP MCU Core](../../walkthroughs/05-low-cost-3dp-mcu-core.md)) — strictly **Core-Only desktop (`4.3"` DSI LCD + `ESP32-P4-NANO` + monolithic 100% 3D-printed `base_shell` + `base_top_plate` + `19 mm plinth_bottom_cover`, zero laser cutting, no plinths/arms/mobility)**.

---

## 1. Power & Signal Schematic Graph

```mermaid
flowchart TB
    subgraph BASE3DP["Monolithic 100% 3DP base_shell (240 x 220 x 98 mm)"]
        J1["Rear DC-099 Barrel Jack J1 (X=+81)\n12V 6-8A UL/CE Desktop Brick (PSU-003)"]
        D1["15SQ045 15A/45V Reverse-Polarity Diode"]
        SW1["Front-Right SW1 (KCD4-203, X=+82)\nMaster Power ON / OFF"]
        LTC["LTC3780 Buck-Boost (base_tray_ltc)\nPre-Set Unloaded to 12.00V"]
        B5V["5V 5A Buck (base_tray_buck5v)\nPre-Set Unloaded to 5.05V"]
        DRV["Waveshare Serial Bus Servo Driver\n(base_tray_driver · Jumper = MCU-UART)"]
        SRV["Pan (ID1) & Tilt (ID2)\nST3215-HS 12V Servos"]
        HUB["Waveshare Dual-Host USB 3.2 Hub (base_tray_hub)\nIN1: Rear USB3-A Ext (usb_ext_clamp)"]
        ADP["2x 5V-Blocked USB-A Adaptors\n(adaptor_base/lid + 1N5822 D4/D5)\nCuts Hub +5V VBUS Back-Power!"]
        J1 ==> D1 ==> SW1
        SW1 ==> LTC ==> DRV ==> SRV
        SW1 ==> B5V ==> HUB
        HUB <--> ADP
    end

    subgraph HEAD_MCU["mcu-mod Head (140 x 96 x 150 mm · head_front + common/head_rear)"]
        P4N["Waveshare ESP32-P4-NANO-WIFI6-DB\n(mcu_tray_nano · 5V Logic Power)"]
        LCD["Waveshare 4.3-in 800x480 DSI Touch LCD"]
        CAM["Arducam 5MP OV5647 AF CSI Camera\n(Magnetic N52 Privacy Shutter)"]
        SENS["Front sensor_bar: VL53L5CX ToF (0x29)\n+ HLK-LD2420 24 GHz Radar (UART)"]
        AUDIO["Chin: 2x INMP441 I2S Stereo Mics\nCeiling: 3W 4-Ohm Cavity Speaker"]
        IMU["Floor head_floor_tray_imu:\nBNO085 9-DOF IMU (I2C 0x4A)"]
        LVL["TXS0102 2-Ch 3.3V<->5V Level Shifter\n(1 Mbps Servo UART)"]
        P4N <--> LCD
        P4N <--> CAM
        P4N <--> SENS
        P4N <--> AUDIO
        P4N <--> IMU
        P4N <--> LVL
    end

    B5V ==>|"5.0V (18 AWG via Ø22.4 Neck Bore)"| P4N
    ADP <-->|"USB_DBG + USB_OTG (Data+GND Only)"| P4N
    LVL <-->|"5V TX/RX + GND via Neck Bore"| DRV
```

---

## 2. Key Wiring & Safety Notes

| Circuit | Requirement | Why It Matters |
|---|---|---|
| **Hub `USB1` & `USB2` 5 V-Blocked Adaptors** | Solder `GND`, `D+`, `D-` straight through inside `adaptor_base`/`adaptor_lid`; leave Hub `+5 V` disconnected; feed clean `5 V` through `1N5822` (`D4`/`D5`) from `J5`/`J6` | Prevents the USB hub or an external PC from back-powering `ESP32-P4-NANO` when `SW1 = OFF` |
| **Servo Driver Board `2 × 3` Jumper** | Set jumper to **MCU-UART** mode (not USB) | Allows `ESP32-P4-NANO` (`TXS0102` `5 V` UART) to command `ST3215-HS` Pan (`ID 1`) & Tilt (`ID 2`) directly |
| **`LTC3780` Pre-Calibration** | Adjust unloaded output to **`12.00 V`** before plugging in `ST3215-HS` servos | Factory trimmers ship at arbitrary voltages that can over-voltage servos |
| **Barrel Supply Sizing (`PSU-003`)** | Use a UL/CE-listed **`12 V 6–8 A` (`72–96 W`)** center-positive `5.5 × 2.1 mm` adapter | Handles `< 6 A` worst-case combined pan+tilt stall and head load cleanly |

> **Detailed Pinout & Assembly:** See [Walkthrough 05 — Low-Cost 3DP MCU Core](../../walkthroughs/05-low-cost-3dp-mcu-core.md).
