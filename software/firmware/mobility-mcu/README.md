# CotBot™ `v02.00` — Mobility Base & Scissor Lift Real-Time MCU Firmware (`firmware/mobility-mcu/`)

**License:** Apache-2.0 · **Author:** Mandeep Singh Bhatia (`sci.engineer™`)

Real-time firmware for the **`24 V` (`8S` LiFePO4) 2-Deck Compliant Rocker Mobility Base** and **Zero-Bending Motorized Double-X Scissor Lift** (`NEMA 23 2.2–2.4 N·m` + `TB6600` + `2.5:1` `16 T : 40 T` `m = 1.5` `13 mm` PETG-HS spur gears + `TR12×2` + Base `BNO085` IMU on deterministic Bay 1 + opt. `VL53L4CD` height ToF + `INA226` I2C / Smart BMS UART battery telemetry).

## Supported Control MCU Boards (`#define COTBOT_MOBILITY_MCU_BOARD`)

| Board | Macro | CAN / CAN-FD | Shared I2C Bus (`BNO085` + `INA226` + `VL53L4CD`) | Notes |
|---|---|---|---|---|
| **`STM32 Nucleo-G474RE` / `Nucleo-G431RB`** *(Primary Default — 100% pin-compatible `MB1367`!)* | `COTBOT_MCU_NUCLEO_G4` (`1`) | **Native `FDCAN1`** (`PB9`/`PB8` → **`TJA1051T/3`** `3.3 V` breakout; `5 Mbps` CAN-FD or `1 Mbps` CAN 2.0B) | **`I2C3`** (`PC8`/`PC9`, Morpho `CN10-2/1`) → `BNO085` (`0x4A`) + `INA226` (`0x40`) + `VL53L4CD` (`0x29`); **`USART3`** (`PC10`/`PC11`) → Smart BMS UART | `~50` mostly **`5 V`-tolerant** GPIOs, `10+` HW timers; mounts on `mob_tray_mcu_nucleo_g4.3mf`; fits Option 1, Option 2A, AND Option 2B (`4WD Omni`) with 20+ pins spare! |
| **`Arduino UNO R4 WiFi`** *(Optional Drop-In)* | `COTBOT_MCU_UNO_R4_WIFI` (`2`) | **Native `CAN 2.0B`** (`1 Mbps`, `D10` TX / `D13` RX → `TJA1051T/3` `5 V` VIO; *Minima uses `D4`/`D5`*) | **Dedicated `3.3 V` Qwiic (`Wire1`)** (`0` header pins used!) → `BNO085` (`0x4A`) + `INA226` (`0x40`) + `VL53L4CD` (`0x29`); **`Serial1` (`D0`/`D1`)** → Smart BMS UART | Native `5 V` logic (`8 mA`/pin max — buffer E-Stop relay coil w/ transistor!); mounts on `mob_tray_mcu_uno_r4.3mf` with Qwiic aimed directly at Bay 1 `BNO085`! |
| **`ESP32-S3-DevKitC-1`** *(Optional Budget)* | `COTBOT_MCU_ESP32_S3` (`3`) | **Classic `CAN 2.0B`** (`TWAI`, `1 Mbps`, `GPIO 10/11` → `SN65HVD230`/`TJA1051T/3`) | `I2C` (`GPIO 8/9`) → `BNO085` + `INA226` + `VL53L4CD`; `UART` (`GPIO 12/13`) → Smart BMS | `~36` `3.3 V` GPIOs (mounts on `mob_tray_mcu_universal.3mf`; add `1 kΩ / 2 kΩ` divider if `ZS-X11H` `SC` pulls up to `5 V`). |

## Linux Host CAN-FD Integration (`SocketCAN` vs. `CANopen` vs. MCU Bridge)

- **Native Linux `SocketCAN` (`CAN-FD` — Recommended):** Linux kernels include native `CAN-FD` (`sudo ip link set can0 up type can bitrate 1000000 dbitrate 5000000 fd on`). Connect your Linux SBC via native `mttcan` + `TJA1051T/3` (Jetson Orin), `MCP2518FD` SPI HAT (RPi 5), or a `$15–$25` USB-CAN-FD dongle (`CANable 2.0` / `WeAct USB2CANFD` / `Waveshare USB-CAN-FD`). A single `64-byte` CAN-FD frame carries all velocity, lift, odometry, ToF, E-Stop, and `INA226` battery fields at `100 Hz` without `CANopen` EDS/DCF overhead (`ros2_canopen` is only needed if adding industrial `CiA-402` drives like `ZLAC8015D`).
- **Abstracted Through a Bridge MCU:** Works cleanly too — `Arduino UNO Q`'s onboard `STM32U585` (`FDCAN` + `TJA1051`) can bridge the `QRB2210` Debian host onto the `CAN-FD` umbilical, OR connect `Nucleo-G474RE`/`G431RB` directly over its built-in ST-LINK USB-Serial during bench bring-up.

## Supported Wheel-Drive Modes (`#define COTBOT_DRIVE_MODE`)

| Mode | Hardware | Control & Odometry |
|---:|---|---|
| **`0` *(Option 1 Primary Default)*** | **`2 × ZS-X11H` (`6–60 V 400 W`)** or **`2 × JYQD-V7.3E2` (`12–36 V 500 W`)** Hall BLDC drivers + `2 ×` `24 V` *(or `36 V`)* `6"–6.5"` (`Ø165 mm`) BLDC hub wheels | Closed-loop PI velocity (`VR` PWM/analog w/ stiction deadband), **zero-speed-interlocked `ZF` reverse protection** (`≤ 0.35 rad/s`), `EL` enable, `SC` Hall speed pulse interrupt odometry (`90` transitions/rev). |
| **`1` *(Option 2 Swappable Zero-Hub)*** | **`2 × NEMA 23` + `2 × TB6600`** + `3.125:1` (`16 T : 50 T` `m = 1.5`) PETG-HS gears + `Ø152 mm` (`6"`) PU wheels (or `4 ×` for 4WD Omni) | `STEP`/`DIR`/`EN` @ `1/8` microstep = **`5,000 steps/wheel rev`** (`~0.095 mm/step` open-loop odometry, zero external encoders needed). |
| **`2` *(Optional Quiet-FOC Upgrade)*** | `1 × ODESC v3.6 Dual` / `2 × ODESC v4.2` / `MKS XDrive MINI` / `Dual VESC` / `F1` Hoverboard Dual-FOC / `F3` `ZLAC8015D` | UART ASCII (`115200` baud) or `CAN-FD` / `CANopen` closed-loop sinusoidal velocity & encoder telemetry. |

## `24 V` (`8S` LiFePO4) Hardware Protection, `5 V/5 A` Buck & Power Split (`MOB-009`)

- **Wide-input `9–36 V → 5.0 V / 5 A` Logic Buck (`Bay 4R-L`, `mob_tray_power_ina226.3mf`):** An `8S` LiFePO4 pack charges to **`29.2 V`** (exceeding `Nucleo-G4` [`12 V`] and `UNO R4 WiFi` [`24 V`] onboard regulators). Power the MCU strictly from the regulated `5.0 V / 5 A` buck (`E5V` / `5V` pin) behind a **`5 A` inline ATO fuse** on **Leg A (Pre-Relay)** so the MCU, `BNO085`, `INA226`, and CAN-FD stay alive when E-Stop is pressed!
- **Hardware Battery Protection (`Bay 4R-L` + rib-bolted `Bay 4R-U` L-Shelf):** **`XH-M609` `12–36 V` LVC** (`mob_tray_power_upper_protect_fuse.3mf` bolted directly to `chassis_long_rib_right` `20 × 20 mm` M3 rack grid via `5 × M3 × 12` — zero standoffs & `+69 mm` clear of 360° casters!, set **`21.6 V`** cutoff / **`23.6 V`** reconnect) cuts the **`24 V 80 A` `JD2912` electromechanical DC E-Stop relay** (`Bay 4R-L`, w/ `12 AWG` socket + `1N5408` flyback + `1.5KE33CA` `33 V` TVS — NEVER AC TRIAC `SSR-40DA`!) in series with the rear `NC` E-Stop, feeding **Leg B** through the **`4-Way` ATO/ATC LED Blade Fuse Split Block** (`15 A` L + `15 A` R + `10 A` Lift + `5 A` Aux).
- **Scissor Hardware End-Stops & Height ToF (`3` Aligned Grommets):** Dual horizontal perpendicular-approach **`KW12` / `SS-5GL2` roller-lever micro limit switches** (`2 × lift_limit_switch_bracket.3mf`, `X = -125 mm`, `Z = 340.3..346.7 mm` hitting the `7 mm` solid flat lower `2040` Al land below the T-slot: Lower `Y = -171.2` clicks at `0.0 mm` `bed` with `+4.5 mm` open daylight at `desk = 50 mm`, Upper `Y = -4.5` clicks at `361.3 mm` clearing full `355 mm` `high_shelf`, `NC`-wired to `PB0/PC1` on Nucleo-G4 or `A2/A3` on UNO R4 WiFi) drop straight through dedicated **`12 × 10 mm` wire grommets right beside each switch (`(-102, -162)` & `(-148, +18)`)**, while optional `VL53L4CD` (`I2C 0x29`) drops through the front-left **`(-70, -173)`** grommet directly into `Bay 2L`.
- **Optional Front & Rear `35°` Downward `VL53L5CX` `8×8` Cliff / Pothole / Low-Obstacle ToF Imagers (`2 × mob_cliff_tof_mount.3mf`):** Both identical `0.00 g`-support PETG-HS visor mounts bolt onto the universal angle-agnostic `46 × 32.5 mm` cutouts (`2 × M3` @ `X = ±30.5, Z = 196 mm`) in `chassis_front_bulkhead.dxf` & `chassis_rear_bulkhead.dxf` (allowing 20-second `0°–45°` drop-in angle swaps without re-cutting aluminum!). At `35°` down, all 8 rows (`64` zones @ `15 Hz`) sweep **`11.3–86.5 cm`** beyond each `±240 mm` deck bumper to detect both **cliffs/stairs/potholes** (`D_meas > D_ref + 45 mm`) and **low obstacles below the 2D LiDAR plane** (`D_meas < D_ref - 45 mm`). Because both sensors (and optional scissor `VL53L4CD`) boot at `0x29`, wire their `LPn` pins to **`PC4` (Front → `0x30`) & `PC5` (Rear → `0x31`)** on Nucleo-G4 (or `GPIO14`/`47` on ESP32-S3) — OR drop a `$3` **`TCA9548A` (`0x70`)** Qwiic I2C mux into Bay 2L (recommended on `UNO R4 WiFi`, zero extra GPIO wires!).
- **Real-Time Telemetry (`INA226` I2C `0x40` / Smart BMS UART):** High-side **`INA226` (`0–36 V`, `50 A / 75 mV` shunt)** on `+24 V` (keeping `GND` at true `0.00 V`!) shares `I2C3` / Qwiic `Wire1` with `BNO085` (`0x4A`), `VL53L4CD` (`0x29`), and optional Front/Rear `VL53L5CX` (`0x30`/`0x31`). Software thresholds (`evaluate_battery`): Warn `≤ 22.4 V` (`2.80 V/cell`), LVC fault `≤ 20.8 V` (`2.60 V/cell`), over-current fault `≥ 38.0 A`.

## Deterministic Base `BNO085` IMU (`0x4A`) & Chassis Tilt-Guard Interlock

- **Fixed CAD-synced datum (`MOB_IMU_OFFSET_{X,Y,Z}_M`):** Bay 1 (`mob_tray_imu_bno085.3mf` or `mob_tray_imu_universal.3mf`) anchors the base IMU PCB top surface at **`(0.000, -0.170, +0.052) m`** in robot `base_footprint` (`X = 0`, `Y = -170 mm` forward on centerline, `Z = 52 mm` above floor), completely isolated from wheel-motor magnets and high-current `+X` switching paths. Swapping IMUs (`BNO085` ↔ `ICM-42688-P` / `MPU-9250` / `WT901`) requires **zero URDF / `robot_localization` EKF lever-arm edits**.
- **6-DOF Mode:** Configure `BNO085` for **`Game Rotation Vector` (6-DOF gyro + accel, magnetometer disabled)** so wheel-motor magnets and indoor steel rebar never corrupt Nav2 yaw!
- **Tip-over safety (`evaluate_chassis_tilt`):** Warns at `≥ 4.0°` combined pitch/roll; faults (blocks lift extension & stops drive) at `≥ 6.0°` when scissor lift is raised (`> 0.060 m`) or `≥ 10.0°` when collapsed.

## Native Host Unit Test (`11/11` Tests)

```bash
g++ -std=c++17 -O2 -Wall -Werror mobility_safety_controller.cpp test_mobility_safety.cpp -o /tmp/test_mob && /tmp/test_mob
```
