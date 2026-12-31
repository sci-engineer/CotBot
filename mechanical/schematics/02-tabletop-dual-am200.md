# Schematic 02 — Single-Plate Tabletop Dual `AM-ARM200` (`tabletop_am200`, Unified 5-Tier)

**Applies to:** Config 2 (`tabletop_am200`) — `600 × 330 × 5 mm` Al plate + `+210 mm` `2020` arm towers + `plinth_mobility` + **Unified 5-Tier Hybrid Torso** (`batt #2 + batt #1 + dcdc + sbc + base + yoke + ard_head`) + Dual (or Single) `AM-ARM200` (`6× STS3095 + 8× STS3215`).

---

## 1. Dual-Power Feed & Dual-Arm Bus Architecture Graph

```mermaid
flowchart TB
    subgraph PWR_OPT["Power Input Options (Choose Tethered SMPS OR Cordless 2x 4S Packs)"]
        SMPS["Option A — Tethered (Default):\nMean Well LRS-350-12 (12V 29A 350W)\nSet V_ADJ = 12.5-13.0V\nDual 12 AWG XT60 Feeds from 3x V+/V-"]
        BATS["Option B — Cordless Upgrade:\n2x 4S 18-24Ah 3C LiFePO4 + BMS\n+ 2x LVC/40-60A MOSFET Pilot + 2x INA226\n(0x40 Batt#1 / 0x41 Batt#2)"]
    end

    subgraph T_BATT["Tier 1 & 2 — batt #2 (Arms) + batt #1 (Core/SBC) (86 mm each)"]
        B1["batt #1 (Core/SBC Rail)\nXT60E-M + 25A Fuse + 10SQ045\nSingle Front SW1 #1 (BATT/OFF/WALL) + 7.5A Barrel Chg"]
        B2["batt #2 (Dual-Arm Rail)\nXT60E-M + 25A Fuse + 10SQ045\nSingle Front SW1 #2 (BATT/OFF/WALL) + 7.5A Barrel Chg"]
    end

    subgraph T_DCDC["Tier 3 — dcdc (78 mm · 3x Isolated 12.00V Rails + Active Cooling)"]
        LTC1["LTC3780 #1 (12.00V / 14A)\nLeft Arm Dedicated Rail"]
        LTC2["LTC3780 #2 (12.00V / 10-14A)\nCore / Neck / Audio / SBC"]
        LTC3["LTC3780 #3 (12.00V / 14A)\nRight Arm Dedicated Rail"]
        B5V["5V 5A Buck -> Base Logic & Hub"]
        FANS["2x 6015 PWM Fans (EMC2101 0x4C)"]
        XT_L["Rear-Left XT60E-M (X=-68, Z=28)"]
        XT_R["Rear-Right XT60E-M (X=+68, Z=28)"]
        LTC1 ==> XT_L
        LTC3 ==> XT_R
    end

    subgraph TORSO["Tier 4 & 5 — sbc (90 mm) + base (98 mm) + ard_head"]
        P4["Base ESP32-P4-Core + 74AHCT126\nUART1: Neck | UART2: Left Arm | UART3: Right Arm"]
        MOLEXA["Base Rear Molex A (X=+50, Z=34)\nPin1: ARM_L_DATA | Pin2: GND\nPin3: ARM_R_DATA | Pin4: GND"]
        CORE["Head (Arduino UNO Q) + SBC Plinth\n(See Schematic 01 for full head/base netlist)"]
        P4 <--> MOLEXA
        P4 <--> CORE
    end

    subgraph ARMS["Dual AM-ARM200 Manipulators on +210 mm 2020 Towers"]
        ARML["Left AM-ARM200 (6+1 DOF)\nJ1-J3: 3x STS3095 (95 kg-cm)\nJ4-J7: 4x STS3215 (30 kg-cm)\nIDs 1..7 on Bus #2"]
        ARMR["Right AM-ARM200 (6+1 DOF)\nJ1-J3: 3x STS3095 (95 kg-cm)\nJ4-J7: 4x STS3215 (30 kg-cm)\nIDs 1..7 on Bus #3"]
    end

    SMPS ==>|"Feed #1 (12 AWG XT60)"| B1
    SMPS ==>|"Feed #2 (12 AWG XT60)"| B2
    BATS -.-> B1
    BATS -.-> B2
    B1 ==>|"Core Bus"| LTC2
    B1 ==> B5V
    B2 ==>|"Isolated Arm Bus\n(Zero Compute Brownout!)"| LTC1
    B2 ==> LTC3
    LTC2 ==> CORE
    LTC2 ==> FANS
    B5V ==> P4
    XT_L ==>|"14 AWG XT60 (0.8 m)"| ARML
    XT_R ==>|"14 AWG XT60 (0.8 m)"| ARMR
    MOLEXA <-->|"Bus #2 DATA + GND"| ARML
    MOLEXA <-->|"Bus #3 DATA + GND"| ARMR
```

---

## 2. Tabletop Power & Servo Bus Wiring Table

| Harness / Connection | From | To | Spec / Setting |
|---|---|---|---|
| **Tethered SMPS Feed #1** | `LRS-350-12` `V1+/V1-` | `batt #1` Rear `XT60E-M` (`X = +42`) | `12 AWG` silicone; set `LRS-350-12 V_ADJ` to **`12.5–13.0 V`** for peak `LTC3780` efficiency *(Single arm: `LRS-200-12` `17 A`; w/ `AGX Orin`: `LRS-450-12`)* |
| **Tethered SMPS Feed #2** | `LRS-350-12` `V2+/V2-` | `batt #2` Rear `XT60E-M` (`X = +42`) | `12 AWG` silicone; splits `20–28 A` dual-arm surges across both `25 A` fuses & `KCD4` rockers |
| **Left Arm Power** | `dcdc` Rear-Left `XT60E-M` (`X = -68`) | Left `AM-ARM200` `XT60` inlet (`0.8 m`) | `14 AWG` silicone; `LTC3780 #1` calibrated to **`12.00 V`**, `12–14 A` limit |
| **Right Arm Power** | `dcdc` Rear-Right `XT60E-M` (`X = +68`) | Right `AM-ARM200` `XT60` inlet (`0.8 m`) | `14 AWG` silicone; `LTC3780 #3` calibrated to **`12.00 V`**, `12–14 A` limit |
| **Arm Signal Bus #2 / #3** | `base` Rear Molex A (`X = +50`) | Left / Right `AM-ARM200` `3-pin` servo bus | `Pin 1/2` = Left `DATA + GND`; `Pin 3/4` = Right `DATA + GND` (`1 Mbps` half-duplex; servo `VCC` comes ONLY from arm `XT60`, NEVER from `base`!) |
| **Single-Point Ground Tie** | `batt #1 GND` ↔ `batt #2 GND` | `dcdc` star `GND` busbar | Mandatory common signal reference for `UART2/3` servo return path; keep high-current `12 V` arm return on `LTC3780 #1/#3` |

### `AM-ARM200` 2-Zone Parallel Power Trunk (CRITICAL — Do NOT Power-Chain All 7 Servos Through `J1`!)

Each `STS3095` (`J1/J2/J3`) draws `2.5–5.5 A` under `1 kg` load (`~9.5–9.8 A` stall), so a combined arm draws **`8–12 A` continuous (`14 A` peak)** — **`3×–4.5×` above the `3 A` continuous pin rating of a stock `5264-3P` (`2.54 mm`) connector**. Feeding all 7 servos serially through `J1`'s PCB pins risks melted connectors and ground-bounce `1 Mbps` UART dropouts. Keep **`DATA` daisy-chained** (`< 5 mA`), and split **`+12 V` / `GND`** in parallel from the arm base:

```mermaid
flowchart LR
    XT["dcdc Rear XT60E-M\n12.00 V / 14 A (14 AWG)"] --> TAP["Arm Base Power Tap (Behind J1)\n+ 1000 uF / 25 V Low-ESR Cap"]
    TAP -->|"18 AWG Direct (1-3 A)"| J1["J1 Pan (STS3095)"]
    TAP -->|"18 AWG Direct (3-6 A)"| J2["J2 Shoulder (STS3095)"]
    TAP -->|"16 AWG Upper-Arm Trunk"| J3["J3 Elbow (STS3095 · 2-4 A)"]
    J3 -->|"Stock 22 AWG Daisy Chain (~2-4 A Total)"| WRIST["J4 -> J5 -> J6 -> J7 (4x STS3215)"]
```

- **Keep `DATA` separate from the heavy power trunk:** Run the `DATA` pin cleanly `Molex A → J1 → J2 → J3 → J4 → J5 → J6 → J7` (pull only `DATA` between `J1`/`J2`/`J3` so high `12 V` / `GND` current never passes through `J1` or `J2`'s `5264-3P` power pins!).
- **Bench test one arm first:** Load-test one arm at `500 g → 1 kg` (monitoring `J2` servo temp & `1 Mbps` telemetry) before assembling the second arm.

### `AM-ARM200` Servo ID Map (Identical on Bus #2 Left & Bus #3 Right)

| Servo ID | Joint | Servo SKU | Torque | Notes |
|---:|---|---|---:|---|
| `1` | `J1` Base Pan | Feetech `STS3095` | `95 kg·cm` | `12.0 V`, mounted on `arm_wing_plate_mobile` |
| `2` | `J2` Shoulder Lift | Feetech `STS3095` | `95 kg·cm` | Highest torque joint — keep `14 AWG` short |
| `3` | `J3` Elbow Flex | Feetech `STS3095` | `95 kg·cm` | `12.0 V` |
| `4` | `J4` Wrist Flex | Feetech `STS3215` | `30 kg·cm` | `12.0 V` |
| `5` | `J5` Wrist Yaw | Feetech `STS3215` | `30 kg·cm` | `12.0 V` |
| `6` | `J6` Wrist Roll | Feetech `STS3215` | `30 kg·cm` | `12.0 V` |
| `7` | `J7` Parallel Gripper | Feetech `STS3215` | `30 kg·cm` | `12.0 V`, current/torque-limited in firmware |

---

## 3. Bring-Up Safety Notes

1. **Never connect `LTC3780 #1` and `#3` positive outputs together** — each arm has its own isolated `12.00 V / 14 A` rail so a stalled left gripper cannot sag the right arm or compute bus.
2. **Verify `AM-ARM200` servo IDs (`1..7`) one servo at a time** before daisy-chaining each arm onto `ESP32-P4` Bus `#2` (Left) and Bus `#3` (Right).
3. **Zero-waste upgrade to Mobile:** Because Tabletop uses the exact same 5-tier torso & `+210 mm` towers, simply install the two `4S` LiFePO4 battery packs + `LVC/INA226` kits inside `batt #1` & `batt #2`, unbolt `plinth_mobility` (`12× M6`) + towers from the `600×330` plate, and bolt straight onto `scissor_mount_plate.dxf`.
4. **Optional Cordless `2× 4S` Battery Charging Harness:** Lay each `4S` `12.8 V` `18–24 Ah` pack (`≤ 174 × 114 × 76 mm`) with its `≤ 76 mm` axis vertical (`Z`) and route `XT60` / charge leads out the **`+X` (right) side** (`29–38 mm` open room; never across the top face). Program both `XH-M609` LVCs to **`11.2 V` cutoff / `12.4 V` reconnect**, shut down Linux before switching `SW1` (`BATT / OFF / WALL` — break-before-make causes a power cycle), and charge each isolated pack independently (`SW1 = OFF`, or `SW1 = WALL` while running tethered!) via its `7.5 A`-fused rear `5.5 × 2.1 mm` barrel jack with a dedicated **`14.6 V` (`4S` LiFePO4 CC/CV) `≤ 4–5 A` charger** (never exceed `5 A` on a barrel jack and never parallel two `4S` packs at different states of charge!).
