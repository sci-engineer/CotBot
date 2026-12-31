# CotBot™ `v02.00` — Markdown Electrical Schematics & Wiring Specifications

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CC BY 4.0 (Docs) · CERN-OHL-P-2.0 (Hardware)

> **Replaces Legacy KiCad Files:** All CotBot `v02.00` electrical architectures, power trees, bus topologies, pin-to-pin wiring tables, fuse ratings, and pre-power bench checklists are maintained here as version-controlled **Mermaid graphs + structured Markdown tables** — readable directly on GitHub, in any editor, and offline inside `release/v02.00/mechanical/schematics/`.

---

## Configuration Schematic Index

| Schematic | Target Config (`cotbot-configure`) | Power Domain(s) | Key Compute, Bus & Motion Summary |
|---|---|---|---|
| **[01 — Core Hybrid Desktop](01-core-hybrid-desktop.md)** | `core` *(4-Tier Hybrid)* | `12 V` SMPS (`LRS-150-12`) **or** `1× 12.8 V 4S` LiFePO4 | `Arduino UNO Q + Media Carrier` (`5"` LCD, `72 mm` stereo `IMX219`, `VL53L5CX`, floor `BNO085`, `2× 4010` PWM fans, `CAN-FD`) + Quiet Base (`ESP32-P4-Core` + `74AHCT126` 3-bus servo driver, `2× INMP441`, `HLK-LD2420`, Dual-Host USB 3.2 Hub, GbE) + `78 mm` `plinth_dcdc` + `90 mm` `plinth_sbc` + `86 mm` `plinth_bat` |
| **[02 — Tabletop Dual `AM-ARM200`](02-tabletop-dual-am200.md)** | `tabletop_am200` *(Unified 5-Tier)* | Tethered `Mean Well LRS-350-12` (`2× 12 AWG XT60`) **or** `2× 12.8 V 4S` LiFePO4 | Everything in Config 1 + isolated `LTC3780 #1` (Left Arm `12 V/14 A`) & `LTC3780 #3` (Right Arm `12 V/14 A`) + `ESP32-P4` Servo Bus `#2`/`#3` via Rear Molex A into `2× AM-ARM200` (`6× STS3095 + 8× STS3215`) |
| **[03 — Mobile Base ± Scissor Lift](03-mobile-base-and-scissor-lift.md)** | `mobile_base` *(2-Deck ± Lift)* | `25.6 V 24–30 Ah 8S` LiFePO4 (`21.2–29.2 V`) | Rear T-wing `NC` E-Stop + `30 A` breaker + native BMS charge grommet → `INA226` `50 A` high-side shunt → **Leg A (Pre-Relay Logic):** `5 A` fuse → `XH-M609` LVC → `9–36 V → 5 V/5 A` buck → `STM32 Nucleo-G474RE/G431RB` (alt `UNO R4 WiFi`) + `TJA1051T/3` CAN-FD + Bay 1 `BNO085` (`0x4A`) + **Front/Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs (`0x30`/`0x31`, `MOB-013`)**; **Leg B (Switched Actuators):** `24 V 80 A` `JD2912` DC relay (`1N5408` + `1.5KE33CA` `33 V` TVS) → `4-Way` LED blade fuse block → Option 1 `2× ZS-X11H/JYQD` BLDC hubs (or Option 2 `NEMA 23 + TB6600`) + Lift `NEMA 23 + TB6600` + `2× KW12` NC limits + opt. `VL53L4CD` (`0x29`) |
| **[04 — Full Mobile `AM-ARM200` (`19-DOF`)](04-full-mobile-am200.md)** | `mobile_am200` *(Full 3-Domain)* | **3 Isolated Domains:** `12.8 V 4S` Core/SBC + `12.8 V 4S` Dual Arms + `25.6 V 8S` Mobility/Lift | Combines Config 2 (mandatory `2× 4S` battery plinths + full Edge-AI `90 mm` SBC) atop Config 3 via `plinth_mobility` + pinch-free rear spiral-wrapped umbilical carrying **strictly signal + single-point star `GND` + E-Stop interlock (`CAN-FD`, `USB/GbE`, `E-Stop`)** — zero `24 V` ↔ `12 V` positive rail cross-tie! |
| **[05 — Low-Cost 100% 3DP `ESP32-P4` Core](05-low-cost-mcu-core-3dp.md)** | `mcu_core` *(`cotbot-mcu-core/`)* | `12 V 6–8 A` barrel brick (`DC-099 J1`) | Zero-laser-cutting `ESP32-P4-NANO` + `4.3"` DSI LCD + `OV5647` + `VL53L5CX` + `HLK-LD2420` + `2× INMP441` + `BNO085` + `TXS0102` over monolithic 3DP `base_shell` (`LTC3780 12 V` + `5 V/5 A` buck + Dual-Host USB Hub w/ `5 V`-blocked adaptors) |

---

## Global Electrical Safety & Design Rules (All Configurations)

```mermaid
flowchart LR
    R1["1. Pre-Calibrate Every LTC3780\nUnloaded to 12.00 V Before Connecting Servos"]
    R2["2. Never Feed Raw 8S LiFePO4 (29.2 V)\nto Any MCU VIN — Always Use 9-36V -> 5.0V/5A Buck"]
    R3["3. Never Use AC TRIAC SSR-40DA on 24V DC\nUse 24V 80A JD2912 Electromechanical DC Relay"]
    R4["4. Keep 24V Power & Low-Voltage Signals\nSeparated (Right +122 vs Left -122 Chimneys)"]
    R5["5. Never Cross-Charge 4S (14.6V <=5A) vs 8S (29.2V <=5-8A)\nFlip 30A Breaker OFF Before Native 8S Pack Charge"]
    R1 --> R2 --> R3 --> R4 --> R5
```

### Standard I2C Device Address Map (Collision-Free)

| Bus Segment | Device | 7-Bit I2C Address | Pull-Ups & Voltage | Notes |
|---|---|---:|---|---|
| **Head I2C (`UNO Q` Qwiic)** | `BNO085` / `BNO086` Head IMU | `0x4A` *(alt `0x4B`)* | `3.3 V` (onboard) | Mounted on `head_floor_tray_imu.3mf` |
| **Head I2C (`UNO Q` Qwiic)** | `VL53L5CX` `8×8` Front ToF | `0x29` | `3.3 V` (onboard) | Dead-centered at `X = 0`, `Z = 65 mm` |
| **Base / Torso I2C (`ESP32-P4 I2C0`)** | `EMC2101` Dual-Fan PWM Controller | `0x4C` | `3.3 V` (onboard) | Controls `2× 6015` fans in `plinth_dcdc` |
| **Base / Torso I2C (`ESP32-P4 I2C0`)** | `INA226` Torso Battery Monitor #1 / #2 | `0x40` / `0x41` | `3.3 V` (onboard) | Set `A0 = VS` on Batt #2 for `0x41` |
| **Mobility I2C (`Nucleo-G4 I2C3` / `UNO R4 Wire1`)** | `BNO085` Base Chassis IMU (Bay 1) | `0x4A` | `3.3 V` (Qwiic) | 6-DOF Game Rotation Vector (mag OFF!) |
| **Mobility I2C (`Nucleo-G4 I2C3` / `UNO R4 Wire1`)** | `INA226` `24 V` High-Side Battery Monitor | `0x40` | `3.3 V` (Qwiic) | High-side `50 A / 75 mV` shunt (`GND = 0 V`) |
| **Mobility I2C (`Nucleo-G4 I2C3` / `UNO R4 Wire1`)** | `VL53L4CD` Scissor Height ToF *(opt.)* | `0x29` | `3.3 V` (Qwiic) | Drops via `(-70, -173)` grommet to Bay 2L |
| **Mobility I2C (`Nucleo-G4 I2C3` / `UNO R4 Wire1`)** | `2 × VL53L5CX` Front & Rear `35°` Cliff / Obstacle ToF *(`MOB-013`)* | `0x30` (Front) / `0x31` (Rear) *(or `TCA9548A` `0x70`)* | `3.3 V` (Qwiic) | Included standard on `2 × mob_cliff_tof_mount.3mf`; remapped from `0x29` via `LPn` (`PC4`/`PC5`) or `$3` `TCA9548A` mux |

### Standard Wire Gauge & Fuse Reference

| Rail / Circuit | Voltage | Peak Current | Wire Gauge (Silicone) | Protection |
|---|---|---:|---|---|
| Mobility `8S` Pack Main Bus (`XT90` → Breaker → Relay → Fuse Block) | `21.2–29.2 V` | `30–40 A` | `10–12 AWG` | `30 A` Switchable DC Breaker + `1.5KE33CA` `33 V` TVS |
| Mobility BLDC Hub Drivers L & R (`ZS-X11H` / `JYQD`) | `24 V` nom. | `12–15 A` ea | `14 AWG` | `15 A` ATO/ATC LED Blade Fuse per channel |
| Mobility Scissor Lift `TB6600` (`NEMA 23`) | `24 V` nom. | `4–6 A` | `16 AWG` | `10 A` ATO/ATC LED Blade Fuse |
| Mobility Logic Pre-Relay (`XH-M609` → `9–36 V → 5 V/5 A` Buck) | `24 V → 5.0 V` | `2–4 A` | `18 AWG` | `5 A` Inline ATO Fuse (Leg A, stays live on E-Stop!) |
| Torso `4S` Pack / Tethered `12 V` SMPS (`XT60E-M` → `SW1` → `dcdc`) | `10.0–14.6 V` | `15–25 A` | `12–14 AWG` | `25 A` Blade Fuse + `10SQ045` Reverse-Polarity Diode |
| `AM-ARM200` Left & Right `12.00 V` Rails (`LTC3780 #1/#3` → `XT60E-M`) | `12.00 V` reg. | `12–14 A` ea | `14 AWG` | `LTC3780` Hardware Current Limit (`~12 A`) |
| `5 V` Logic / USB Hub / `ESP32-P4` / Neck Power | `5.0 V` / `12 V` | `2–4 A` | `18–20 AWG` | `5 V/5 A` Buck OCP + `BATT_PWR` Neck `18 AWG` |
| Signals (`CAN-FD`, `I2C`, `UART`, `I2S`, `KW12` Limit Switches, E-Stop Coil) | `3.3 V` / `5 V` / `24 V` coil | `< 0.2 A` | `22–26 AWG` twisted | `120 Ω` CAN-FD end termination; `NC` fail-safe limits |

---

> **See Also:** Authoritative system architecture in [`assembly-guide/wiring-and-electronics.md`](../assembly-guide/wiring-and-electronics.md) and visual workbench assembly photos in [`assembly-guide/wiring-and-electronics.md`](../assembly-guide/wiring-and-electronics.md) and [`assembly-guide/README.md`](../assembly-guide/README.md).
