# Schematic 03 — 2-Deck Mobile Base ± Motorized Scissor Lift (`mobile_base`)

**Applies to:** Config 5 (`mobile_base`, standalone `230 mm` 2-deck base **or** `536–891 mm` with `6× 60 mm` standoffs + `TR12×2` Scissor Lift) and **Domain 3** of Full Mobile `AM-ARM200` (`mobile_am200`).

---

## 1. `24 V` (`8S` LiFePO4) 2-Leg Protection, E-Stop Relay & Power Split Graph

> **CRITICAL:** An `8S` LiFePO4 pack charges to **`29.2 V`** — **NEVER** connect battery `+` to `Nucleo-G4` (`12 V` max) or `UNO R4 WiFi` (`24 V` max) `VIN`! Always feed the MCU from the wide-input **`9–36 V → 5.0 V / 5 A` buck** on **Leg A**. And **NEVER** use an AC TRIAC `SSR-40DA` on `24 V DC` (it latches permanently ON!) — use the **`24 V 80 A` `JD2912` electromechanical automotive SPST-NO DC relay**.

```mermaid
flowchart TB
    subgraph REAR["Rear T-Wing Bulkhead (Z = 193 mm · Outside Battery)"]
        CHG_G["Native Charge Grommet (34x24 mm, X=+122)\nPack Factory IEC 3-Pin / BMS Separate Charge Port"]
        BRK["30A Switchable DC Breaker (X=+150)\nSWITCH OFF DURING CHARGING!"]
        ESTOP["Ø40 mm NC E-Stop Mushroom (X=-135)\nDual Contacts: Relay Coil + MCU Sense"]
    end

    subgraph PACK_BLK["Center Rear-Biased Battery Bay (180 mm Tall · Y=+114)"]
        BAT["25.6V 24Ah 3C 8S4P (Robu IFR 32650)\nOR <=148x210x152 mm 30Ah 2C 8S2P\n21.2V-29.2V · Amass XT90 Discharge"]
    end

    subgraph BAY4R_L["Bay 4R-L — Lower Deck (mob_tray_power_ina226.3mf)"]
        SHUNT["INA226 High-Side 50A/75mV Shunt\n(I2C 0x40 · Keeps GND = 0.00V!)"]
        BUCK5["Wide-Input 9-36V -> 5.0V / 5A Buck\nShields MCU from 29.2V Charge!"]
        RELAY["24V 80A JD2912 DC E-Stop Relay\n+ Pre-Wired 12 AWG Socket\n+ 1N5408 Flyback Diode Across Coil\n+ 1.5KE33CA 33V Bidirectional TVS on Output"]
    end

    subgraph BAY4R_U["Bay 4R-U — Rib-Bolted L-Shelf @ Z=115 (mob_tray_power_upper_protect_fuse.3mf)"]
        YSPLIT["XT90 / XT60 / WAGO 221-615\n2-Leg Power Split Saddle"]
        LVC["XH-M609 12-36V Hardware LVC\nCutoff: 21.6V | Reconnect: 23.6V"]
        FUSE4["4-Way ATO/ATC LED Blade Fuse Block\nCh1: 15A Left Wheel | Ch2: 15A Right Wheel\nCh3: 10A Scissor Lift | Ch4: 5A Aux/Fan"]
    end

    subgraph LOADS["24V & 5V Loads"]
        MCU_PWR["5.0V Logic Bus (Stays LIVE on E-Stop!)\nBay 2L MCU (E5V/5V Pin) + TJA1051\n+ Bay 1 BNO085 + INA226 + VL53L4CD"]
        WDRV["Bay 2R Wheel Drivers\nOption 1: 2x ZS-X11H / JYQD (BLDC Hubs)\nOR Option 2: 2x/4x TB6600 (NEMA 23)"]
        LDRV["Bay 4L Scissor Lift TB6600\n-> NEMA 23 2.2 N-m Stepper"]
        FAN80["Front 80 mm 24V Fan (2A Inline Fuse)"]
    end

    CHG_G -.->|"29.2V CC/CV Charger\n(Breaker OFF!)"| BAT
    BAT ==>|"10 AWG XT90"| BRK ==>|"10 AWG"| SHUNT ==>|"10 AWG"| YSPLIT

    YSPLIT ==>|"LEG A (Pre-Relay Logic)\n5A Inline ATO Fuse"| LVC
    LVC ==>|"Protected 24V Logic"| BUCK5 ==>|"5.00V / 5A"| MCU_PWR

    LVC -.->|"LVC Contact"| ESTOP
    ESTOP -.->|"24V Coil Loop\n(NC E-Stop + LVC in Series)"| RELAY
    YSPLIT ==>|"LEG B (High-Current Actuators)\n12 AWG -> Pin 30 -> Pin 87"| RELAY ==>|"12 AWG"| FUSE4

    FUSE4 ==>|"Ch1 15A / Ch2 15A (14 AWG)"| WDRV
    FUSE4 ==>|"Ch3 10A (16 AWG)"| LDRV
    FUSE4 ==>|"Ch4 5A (18 AWG)"| FAN80
```

---

## 2. Mobility Control MCU, Sensors, Wheel Drives & Scissor Lift Signal Graph

```mermaid
flowchart LR
    subgraph BAY2L["Bay 2L — Mobility Control MCU (mob_tray_mcu_nucleo_g4 / uno_r4)"]
        MCU["Primary: STM32 Nucleo-G474RE / G431RB\n(3.3V Logic, 5V-Tolerant I/O, FDCAN1)\nAlt: Arduino UNO R4 WiFi (CAN 2.0B + Qwiic)"]
        CANX["TJA1051T/3 CAN-FD Transceiver\n(5V VCC, 3.3V VIO, 120-Ohm Term)"]
        MCU <-->|"PA11/PA12 (FDCAN1)\nor D4/D5 (UNO R4)"| CANX
    end

    subgraph I2C_BUS["Shared 3.3V I2C Bus (Nucleo I2C3 PC8/PC9 or UNO R4 Qwiic Wire1)"]
        IMU["Bay 1: BNO085 9-DOF IMU (0x4A)\nFixed Datum (0, -170, 52 mm)\n6-DOF Game Rotation Vector (Mag OFF)"]
        INA["Bay 4R-L: INA226 Monitor (0x40)\n0-36V / 50A High-Side Shunt"]
        TOF["Optional Scissor VL53L4CD ToF (0x29)\nvia (-70, -173) Grommet"]
        CLIFF["Front + Rear 35-deg VL53L5CX 8x8 (MOB-013)\nCliff / Pothole / Low-Obstacle ToFs (0x30 / 0x31)\nvia LPn (PC4/PC5) or $3 TCA9548A (0x70) Mux"]
    end

    subgraph BAY2R["Bay 2R — Wheel Drivers (Pick Option 1 OR Option 2)"]
        OPT1["Option 1 Default: 2x ZS-X11H / JYQD\nVR (PWM+RC) | ZF (Dir) | EL (En) | SC (Hall Odom)\n-> 2x 6-6.5in 24V/36V BLDC Hub Wheels"]
        OPT2["Option 2 Zero-Hub: 2x/4x TB6600\nSTEP / DIR / EN (1/8 Microstep = 5000 stp/rev)\n-> NEMA 23 + 3.125:1 (16T:50T) Gears"]
    end

    subgraph LIFT["Bay 4L + Upper Scissor Deck (0..355 mm Stroke)"]
        TB_L["Bay 4L: Scissor TB6600\nSTEP / DIR / EN -> NEMA 23 (2.5:1 TR12x2)"]
        LIM_LO["Lower KW12 Limit (bed 0 mm, NC)\nHoriz X=-125 Y=-171.2 -> (-102,-162) Grommet"]
        LIM_HI["Upper KW12 Limit (361 mm, NC)\nHoriz X=-125 Y=-4.5 -> (-148,+18) Grommet"]
    end

    HOST["Host SBC / Arduino UNO Q / ROS 2\nSocketCAN (1 Mbps / 5 Mbps CAN-FD)\nvia Left Signal Chimney (-122,+145)"]

    CANX <-->|"CAN_H / CAN_L + GND"| HOST
    MCU <-->|"SDA / SCL (3.3V)"| IMU
    MCU <-->|"SDA / SCL (3.3V)"| INA
    MCU <-->|"SDA / SCL (3.3V)"| TOF
    MCU <-->|"Qwiic I2C + LPn (or TCA9548A)"| CLIFF
    MCU <-->|"PWM / DIR / EN / Hall IRQ"| OPT1
    MCU -.->|"STEP / DIR / EN"| OPT2
    MCU -->|"STEP / DIR / EN"| TB_L
    LIM_LO -->|"NC to GND (Pull-Up)"| MCU
    LIM_HI -->|"NC to GND (Pull-Up)"| MCU
```

---

## 3. Exact Firmware Pin Mapping (`cotbot_mobility_pins.h`)

| Signal Function | `STM32 Nucleo-G474RE / G431RB` *(Primary)* | `Arduino UNO R4 WiFi` *(Alt)* | `ESP32-S3` *(Legacy Opt.)* | Electrical Spec |
|---|---|---|---|---|
| **CAN-FD TX / RX** | `PB9` / `PB8` (`FDCAN1`, `D14/D15`) | `D10` (`CTX`) / `D13` (`CRX`) (`CAN 2.0B`) | `GPIO10` / `GPIO11` (`TWAI`) | To `TJA1051T/3` (`VIO = 3.3 V` on G4/S3, `5 V` on UNO R4) |
| **Shared I2C SCL / SDA** | `PC8` / `PC9` (`I2C3`, Morpho `CN10-2/1`) | Qwiic `Wire1` (`3.3 V`!) | `GPIO9` / `GPIO8` | `BNO085 (0x4A)` + `INA226 (0x40)` + Front/Rear `VL53L5CX (0x30/0x31, MOB-013)` + opt. `VL53L4CD (0x29)` |
| **Front / Rear Cliff `VL53L5CX` `LPn` (`MOB-013`)** | `PC4` (`CN10-34`) / `PC5` (`CN10-6`) | Use `$3` `TCA9548A` (`0x70`) Qwiic mux | `GPIO14` / `GPIO47` | Boot-time remap `0x29 → 0x30` (Front) & `0x31` (Rear); `2 × mob_cliff_tof_mount.3mf` (`11.3–86.5 cm` sweep!) |
| **Left Wheel `VR/STEP`, `ZF/DIR`, `EL/EN`, `SC`** | `PA8`, `PB10`, `PB4`, `PA10` (`EXTI`) | `D3`, `D7`, `D8`, `D2` (`IRQ`) | `GPIO4`, `5`, `6`, `7` | `ZS-X11H VR` uses `10 kΩ + 1 µF` RC filter or `DAC`; `ZF` gated at `≤ 0.35 rad/s` |
| **Right Wheel `VR/STEP`, `ZF/DIR`, `EL/EN`, `SC`** | `PB3`, `PB5`, `PA9`, `PC7` (`EXTI`) | `D6`, `D9`, `D12`, `D4` (`IRQ`) | `GPIO15`, `16`, `17`, `18` | `SC` Hall speed pulse = `90` transitions/rev on `Ø165 mm` hub |
| **Scissor `TB6600` `STEP`, `DIR`, `EN`** | `PA0`, `PA1`, `PA4` (`A0–A2`) | `D11`, `A0`, `A1` | `GPIO21`, `38`, `39` | `TB6600` set `1/8` microstep, `2.5–3.0 A` peak (`SW1–6`) |
| **Scissor Lower `KW12` (`bed`, `0 mm`)** | `PB0` (`A3`, `INPUT_PULLUP`) | `A2` (`INPUT_PULLUP`) | `GPIO40` | Wired **NC to GND** (`HIGH` = tripped or broken wire = safe stop!) |
| **Scissor Upper `KW12` (`361 mm`)** | `PC1` (`A4`, `INPUT_PULLUP`) | `A3` (`INPUT_PULLUP`) | `GPIO41` | Wired **NC to GND** (`HIGH` = tripped or broken wire = safe stop!) |
| **E-Stop Hardware Sense / Relay Enable** | `PC0` (`A5`) / `PC2` (`CN7-35`) | `A4` / `A5` *(buffer w/ NPN/MOSFET!)* | `GPIO42` / `GPIO2` | Reads auxiliary NC contact & drives `24 V 80 A` `JD2912` coil loop |

### Scissor Sensor & Limit-Switch Grommet Routing (Zero Extra LiDAR FOV Loss!)

| Upper & Sensor Deck Grommet | Coordinates (`X, Y`) | Size | Wires Carried | Lower-Bay Path to Bay 2L MCU |
|---|---|---|---|---|
| **Front ToF Grommet** | `(-70.0, -173.0)` | `16 × 14 mm` | `VL53L4CD` `4-pin` Qwiic/JST-SH | Drops straight onboard directly over Bay 2L MCU |
| **Lower `KW12` Grommet** | `(-102.0, -162.0)` | `12 × 10 mm` | Lower `KW12` `2-pin` twisted pair | `28 mm` from horizontal Lower switch (`-125, -171.2`) → drops beside `Y = -170..-130` rib window into Bay 2L |
| **Upper `KW12` Grommet** | `(-148.0, +18.0)` | `12 × 10 mm` | Upper `KW12` `2-pin` twisted pair | `28 mm` from horizontal Upper switch (`-125, -4.5`) → drops beside `Y = +32..+68` rib window into Bay 2L |

---

## 4. Pre-Power Bring-Up Checklist

1. **Test `JD2912` Relay & E-Stop BEFORE installing `15 A`/`10 A` actuator fuses:** Power Leg A only, confirm `5.00 V` on buck output, verify pressing E-Stop immediately drops `JD2912` coil (`Pin 85–86`) with audible click while Bay 2L MCU stays powered (`5.0 V` live!) and reports `ESTOP_ACTIVE`.
2. **Verify `1N5408` flyback diode polarity across `JD2912` pins `85–86`:** Cathode band (`|`) to `+24 V` switched coil side (`Pin 86`), anode to `GND` (`Pin 85`) — reversed diode will short the coil!
3. **Program `XH-M609` LVC:** Set cutoff **`21.6 V`** (`2.70 V/cell` on `8S` LiFePO4) and hysteresis **`2.0 V`** (reconnect at `23.6 V`).
4. **Verify `KW12` NC failsafe & `I2C` scan:** Confirm `i2c` detects `0x4A` (`BNO085`), `0x40` (`INA226`), Front/Rear `VL53L5CX` (`0x30`/`0x31` via `LPn` `PC4`/`PC5` or behind `TCA9548A` `0x70`; capture flat-floor `D_ref[8][8]` matrix on level floor to detect cliffs `>+45 mm` & low obstacles `<-45 mm`), and optional `0x29` (`VL53L4CD`), and manually press both horizontal `KW12` rollers (`bed = 0 mm` & `max = 361.3 mm`) to confirm instant firmware halt before homing the scissor lift.
5. **Mobile Base `8S` Charging Harness & Breaker-OFF Procedure:**
   - **Native BMS Charge Port Only:** Route the `25.6 V 24–30 Ah` pack's factory native charging lead (`IEC 3-Pin` / factory BMS charge plug) uncut through the rear T-wing `34 × 24 mm` rubber grommet (`29.0 mm` top + `32.5 mm` rear wire clearance in the `180 mm` bay; keep any `JST-XH` balance lead insulated inside the bay). Do **not** replace the factory charge lead with a low-current barrel jack or wire a `KCD4` switch in the `24 V` path.
   - **Charger Spec & Current Cap:** Use a dedicated **`29.2 V` (`8S` LiFePO4 CC/CV) charger** capped to the native plug's rating (**`≤ 5–8 A`** on `IEC 3-Pin` / `XLR` / `GX16`; never push `1C` `24–30 A` through a `5–10 A` connector, and never use a `24 V` lead-acid or `6S`/`7S` Li-ion charger!).
   - **Mandatory 4-Step Charge Sequence:** **(1)** Press rear `Ø40 mm` **E-Stop** → **(2)** Flip rear **`30 A` Switchable DC Breaker `OFF`** (isolates the entire `24 V` bus from `29.2 V` charge voltage & prevents accidental motion) → **(3)** Plug `29.2 V` CC/CV charger into native rear grommet lead → **(4)** Unplug charger after full LED before turning the `30 A` breaker `ON` and releasing E-Stop.
   - **Label the Port:** Permanently tag the rear grommet lead **`29.2 V 8S LiFePO4 ONLY · BREAKER OFF TO CHARGE`** so it is never confused with `14.6 V` (`4S`) torso chargers.
6. **Power-Off Scissor Fail-Safe (`TR12×2` Single-Start Only!):** On battery loss, E-Stop, or breaker trip, the single-start `TR12×2` leadscrew (`λ = 3.31° ≪ φ ≈ 8.5°–11.3°`) locks mechanically with `300+ kgf` passive hold and **will NOT fold or collapse** (zero load on the `NEMA 23` or `16T`/`40T` gears). **Never substitute a multi-start `TR12×8` leadscrew or ballscrew**, as those back-drive and drop on power loss.
