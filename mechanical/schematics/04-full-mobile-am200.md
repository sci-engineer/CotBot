# Schematic 04 — Full Mobile `AM-ARM200` (`mobile_am200`, `19-DOF` 3-Domain Isolation)

**Applies to:** Config 3 (`mobile_am200`) — Complete 19-DOF cordless mobile manipulator combining **Domain 1 (Core/SBC `12.8 V 4S`)**, **Domain 2 (Dual `AM-ARM200` `12.8 V 4S`)**, and **Domain 3 (2-Deck Mobility Base + `NEMA 23` Scissor Lift `25.6 V 8S`)**.

---

## 1. Three-Domain Isolated Power & Pinch-Free Umbilical Graph

> **Strict Power-Domain Isolation Rule:** NEVER tie the `+24 V` mobility bus to either `+12.8 V` torso battery bus! The three domains share **ONLY a single-point star signal `GND` reference** and low-voltage communication (`CAN-FD`, `USB/Ethernet`, and the `E-Stop` interlock loop) routed inside the pinch-free **`Ø12–16 mm` spiral-wrapped rear umbilical** behind the `Y = +165 mm` fixed scissor pivot.

```mermaid
flowchart TB
    subgraph D1["DOMAIN 1 — Head, Base & Edge-AI SBC (Isolated 12.8V 4S LiFePO4)"]
        BAT1["batt #1 (86 mm · 4S 18-24Ah 3C LiFePO4)\n25A Fuse + 10SQ045 + LVC/MOSFET + INA226 (0x40)\nSingle Front SW1 #1 (BATT / OFF / WALL)"]
        DCDC_CORE["dcdc (78 mm): LTC3780 #2 (12.00V)\n+ 5V 5A Buck + 2x 6015 PWM Fans (EMC2101 0x4C)"]
        SBC["sbc (90 mm · MANDATORY Full Edge-AI)\nUser SBC (Orin Nano/AGX/RPi5/VENTUNO Q)\n+ Rear 4010 Fan + Opt. 2x 52mm Speakers/TPA3110"]
        BASE["base (98 mm · Quiet Zone)\nESP32-P4-Core + 74AHCT126 (3 Servo Buses)\nDual-Host USB 3.2 Hub + GbE + 2x INMP441 + Radar"]
        HEAD["ard_head (Arduino UNO Q + Media Carrier)\n5in LCD + 72mm Stereo IMX219 + VL53L5CX\nFloor BNO085 + 2x 4010 Fans + CAN-FD"]
        BAT1 ==> DCDC_CORE ==> BASE ==> HEAD
        DCDC_CORE ==> SBC
    end

    subgraph D2["DOMAIN 2 — Dual AM-ARM200 Manipulation (Isolated 12.8V 4S LiFePO4)"]
        BAT2["batt #2 (86 mm · MANDATORY 2nd 4S 18-24Ah 3C Pack)\n25A Fuse + 10SQ045 + LVC/MOSFET + INA226 (0x41)\nSingle Front SW1 #2 (BATT / OFF / WALL)"]
        LTC_LR["dcdc (78 mm): LTC3780 #1 (12.00V/14A Left)\n& LTC3780 #3 (12.00V/14A Right)\n-> Rear XT60E-M (X=+-68 mm)"]
        ARMS["Dual AM-ARM200 on +210 mm 2020 Towers\n6x STS3095 + 8x STS3215 (14 DOF)"]
        BAT2 ==> LTC_LR ==> ARMS
    end

    subgraph UMB["Pinch-Free Rear Umbilical (Behind Y=+165 Pivot -> plinth_mobility Rear Portal)"]
        SIG_L["Left Signal Chimney (-122,+145) & Spiral Wrap:\n1. CAN-FD Twisted Pair (CAN_H / CAN_L, 1/5 Mbps)\n2. Single-Point Signal GND Reference (18 AWG)\n3. E-Stop Interlock Status Pair (To SBC / ESP32-P4)\n4. Sensor Mezzanine USB3 / Ethernet (LiDAR / RGB-D -> SBC)"]
    end

    subgraph D3["DOMAIN 3 — 2-Deck Mobility Base & Scissor Lift (Isolated 25.6V 8S LiFePO4)"]
        MBAT["25.6V 24-30Ah 8S LiFePO4 (180 mm Bay)\nRear T-Wing: NC E-Stop + 30A Breaker + Native Charge Grommet"]
        MPWR["Bay 4R 2-Tier Rib-Rack Corridor (Zero Standoffs!)\nLower: 9-36V->5V/5A Buck + 24V 80A JD2912 Relay + INA226\nUpper L-Shelf: 4-Way Fuse Block + XH-M609 LVC"]
        MMCU["Bay 2L: STM32 Nucleo-G474RE/G431RB + TJA1051T/3\n+ Bay 1 BNO085 (0x4A) + 2x KW12 Limits + Opt. VL53L4CD"]
        MACT["Bay 2R: 2x ZS-X11H/JYQD (BLDC Hubs) OR NEMA 23 Pods\n+ Bay 4L: Scissor Lift TB6600 -> NEMA 23 (TR12x2)"]
        SENS["60 mm Open Sensor Mezzanine (User Sensors)\nDual/Single LiDAR + Front RGB-D -> USB/Eth Up Umbilical"]
        MBAT ==> MPWR ==> MACT
        MPWR ==>|"Leg A 5V (Live on E-Stop)"| MMCU
        MMCU <--> MACT
    end

    BASE <-->|"Molex A: Bus #2/#3 DATA"| ARMS
    BASE <-->|"Molex B: CAN-FD + GND"| SIG_L
    SBC <-->|"USB3 / Ethernet"| SIG_L
    SIG_L <-->|"CAN-FD + GND + E-Stop"| MMCU
    SIG_L <-->|"USB3 / Ethernet"| SENS
```

---

## 2. Inter-Domain Umbilical Conductor & Chimney Assignment

To eliminate EMI between `24 V` motor PWM switching and `USB 3.0` / `CAN-FD` / `LiDAR` signals, CotBot separates the two vertically aligned `26 × 38 mm` deck chimneys by **`244 mm`**:

| Chimney / Route | Position (`X, Y`) | Allowed Conductors | Strictly Prohibited |
|---|---|---|---|
| **Left Signal Chimney + Rear Spiral Wrap** | `(-122, +145)` → rear `Y = +216` slot → `plinth_mobility` rear tunnel | `CAN_H / CAN_L` twisted pair (`120 Ω` terminated at Head & Mobility MCU), `18 AWG` star signal `GND`, E-Stop auxiliary status pair, Sensor Mezzanine `LiDAR` & `RGB-D` USB/Ethernet cables up to `sbc` | Any `24 V` or `12 V` motor-power wire |
| **Right Power Chimney** | `(+122, +145)` | Reserved strictly for optional `24 V` mezzanine sensor/compute auxiliary power (if user adds a `24 V`-powered LiDAR or compute rail) | Low-level analog audio or unshielded I2C |

---

## 3. CAN-FD Network Topology (`1 Mbps` Arb / `5 Mbps` Data)

```mermaid
flowchart LR
    T1["120-Ohm Terminator"] --- HEAD_N["Node 1: Head Arduino UNO Q\n(STM32U585 FDCAN + TJA1051)"]
    HEAD_N --- BASE_N["Node 2: Base ESP32-P4-Core\n(TWAI · Stub < 15 cm)"]
    BASE_N --- SBC_N["Node 3: SBC SocketCAN\n(Orin mttcan / RPi5 MCP2518FD / USB-CAN-FD · Stub < 20 cm)"]
    SBC_N --- MOB_N["Node 4: Mobility Nucleo-G4\n(FDCAN1 + TJA1051T/3)"] --- T2["120-Ohm Terminator"]
```

- **Fail-Safe E-Stop Behavior Across All 3 Domains:** Pressing the rear-left `Ø40 mm` NC E-Stop mushroom button immediately **opens the `24 V 80 A` `JD2912` relay** (killing both wheel drives & the `TR12×2` scissor lift hardware-directly while the single-start `TR12×2` holds `300+ kgf` passively!), while **Leg A (`5 V`)** keeps the Mobility MCU alive to broadcast `ESTOP_ACTIVE` over `CAN-FD` at `100 Hz` so `ESP32-P4` and the Edge-AI SBC immediately command safe zero-torque / hold states on both `AM-ARM200` arms!

---

## 4. Three-Pack Charging Harness & Safety Table

| Battery Pack | Location & Orientation | Chemistry / Voltage | Charger Output & Safe Current Limit | Charging Harness / Port | `XH-M609` LVC Cut / Reconnect | Mandatory Pre-Charge State |
|---|---|---|---:|---|---|---|
| **Torso Pack #1 (Core/SBC)** | `batt #1` (`86 mm`, `≤ 76 mm` vertical `Z`, leads out **`+X` right** — zero top-face wires!) | `4S` LiFePO4 (`12.8 V` nom., `18–24 Ah`) | **`14.6 V` CC/CV · `≤ 4–5 A`** *(barrel-jack thermal cap!)* | Rear `M8` `5.5 × 2.1 mm` barrel (`X = +76`, `7.5 A` inline fuse + dust cap) | **`11.2 V`** / `12.4 V` *(ahead of `10.6 V` BMS)* | **`SW1 #1 = OFF`** *(or `WALL` while tethered; shut down Linux before flipping `SW1`!)* |
| **Torso Pack #2 (Dual Arms)** | `batt #2` (`86 mm`, `≤ 76 mm` vertical `Z`, leads out **`+X` right** — zero top-face wires!) | `4S` LiFePO4 (`12.8 V` nom., `18–24 Ah`) | **`14.6 V` CC/CV · `≤ 4–5 A`** *(charge independently!)* | Rear `M8` `5.5 × 2.1 mm` barrel (`X = +76`, `7.5 A` inline fuse + dust cap) | **`11.2 V`** / `12.4 V` *(ahead of `10.6 V` BMS)* | **`SW1 #2 = OFF`** *(or `WALL` while tethered)* |
| **Mobility Pack (`24–30 Ah`)** | Mobility `180 mm` bay (`29 mm` top + `32.5 mm` rear wire room) | `8S` LiFePO4 (`25.6 V` nom., `24–30 Ah`) | **`29.2 V` CC/CV · `≤ 5–8 A`** *(matched to native plug!)* | Factory native BMS charge lead via T-rear `34 × 24 mm` grommet (`IEC 3-Pin` / factory plug) | **`21.6 V`** / `23.6 V` *(ahead of `21.2 V` BMS)* | **1. Press E-Stop → 2. Flip Rear `30 A` DC Breaker `OFF`!** |

> **CRITICAL ANTI-MIXUP & HARNESS RULES:**
> - **Never mix `14.6 V` (`4S`) and `29.2 V` (`8S`) chargers!** Permanently color-label torso jacks **`14.6 V 4S · MAX 5 A`** and the mobile base grommet lead **`29.2 V 8S ONLY · BREAKER OFF TO CHARGE`**.
> - **Never exceed `5 A` through a `5.5 × 2.1 mm` barrel jack** (even if the battery supports `1C` `18 A` charging), and **never parallel `batt #1` and `batt #2`** onto a single charger.
> - **Never use lead-acid or `3S`/`6S`/`7S` Li-ion chargers** on LiFePO4 packs, and always unplug the `29.2 V` mobile charger **before** switching the rear `30 A` DC breaker back `ON`.
