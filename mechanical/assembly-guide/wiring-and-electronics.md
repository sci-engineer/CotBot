# CotBot™ `v02.00` — Electrical Wiring, 3-Domain Power Isolation & Configuration Schematics

To prevent motor surge resets, ground-loop noise on stereo CSI cameras, and brownouts during dual-arm or wheel acceleration, **CotBot™ `v02.00`** strictly separates power into **three isolated domains** sharing only a clean single-point signal reference (`GND`).

> **Full Configuration-Specific Markdown Schematics (Mermaid Graphs, Pinouts, Fuses & Bring-Up Checklists — Replaces Legacy KiCad!):**
> - **[Master Schematics Index, I2C Address Map & Global Safety Rules](../schematics/README.md)**
> - **[01 — Core Hybrid Desktop (`core`, 4-Tier)](../schematics/01-core-hybrid-desktop.md)**
> - **[02 — Single-Plate Tabletop Dual `AM-ARM200` (`tabletop_am200`, Unified 5-Tier)](../schematics/02-tabletop-dual-am200.md)**
> - **[03 — Standalone 2-Deck Mobile Base ± `NEMA 23` Scissor Lift (`mobile_base`)](../schematics/03-mobile-base-and-scissor-lift.md)**
> - **[04 — Full `19-DOF` Mobile Diff-Drive + Scissor Lift + Dual `AM-ARM200` (`mobile_am200`)](../schematics/04-full-mobile-am200.md)**
> - **[05 — Low-Cost Core-Only 100% 3DP `ESP32-P4` Desktop (`mcu_core`)](../schematics/05-low-cost-mcu-core-3dp.md)**

---

```mermaid
flowchart TB
    subgraph D1["Domain 1: Head, Quiet Base & SBC (12.8V 4S LiFePO4 OR Tethered 12V SMPS)"]
        BAT1["batt #1 (86 mm: Single SW1 BATT/OFF/WALL + 25A Fuse/Diode + XT60E-M; opt. 4S LiFePO4)"]
        SBC["sbc (90 mm: Buck-Boost DC-DC + Twin 52mm Speakers + TPA3110; opt. Full Edge-AI)"]
        BASE["Quiet Base (98 mm: ESP32-P4-Core + 74AHCT126 3-Bus + USB-HUB-4U + 2x INMP441 + Radar)"]
        HEAD["ard-mod Head (Arduino UNO Q + Media Carrier ONLY + 5in LCD + 72mm Stereo IMX219 + ToF + BNO085)"]
        BAT1 ==> SBC
        BAT1 ==> BASE
        BASE ==> HEAD
        HEAD -. "Shielded 3.5mm Stereo Line-Out (Down Neck Bore)" .-> SBC
    end

    subgraph D2["Domain 2: Dual AM-ARM200 Manipulation (Isolated 12.8V 4S LiFePO4 OR LRS-350-12)"]
        BAT2["batt #2 (86 mm: Single SW1 BATT/OFF/WALL + 25A Fuse/Diode + XT60E-M; opt. 4S LiFePO4)"]
        DCDC["dcdc (78 mm: 3x 90-deg LTC3780 12.00V + 5V/5A Buck + 2x 6015 PWM Fans + EMC2101)"]
        ARMS["Left & Right AM-ARM200 (6x STS3095 + 8x STS3215 via Rear XT60E-M + Base 4-Pin Molex)"]
        BAT2 ==> DCDC ==> ARMS
        BASE -. "2x Rear 4-Pin Molex UART Servo Bus" .-> ARMS
    end

    subgraph D3["Domain 3: 2-Deck Mobility Base & NEMA 23 Scissor Lift (25.6V 8S LiFePO4)"]
        MBAT["25.6V 24Ah 8S4P / 30Ah LiFePO4 (Native BMS Charge Grommet + 30A Breaker -> INA226 50A Shunt)"]
        LOG["Leg A (Logic, Always-On): 5A Fuse -> XH-M609 LVC (21.6V) -> 9-36V->5.0V/5A Buck -> Nucleo-G4 + TJA1051 + Base BNO085"]
        ACT["Leg B (Actuators): 24V 80A JD2912 DC E-Stop Relay (1N5408 + 33V TVS) -> 4-Way Blade Fuse Block (15A/15A/10A/5A)"]
        MPOD["Option 1: 2x ZS-X11H/JYQD + 2x 6-6.5in BLDC Hubs (OR Opt. 2 NEMA 23) + Lift TB6600/NEMA 23 + Horiz KW12 Limits"]
        MBAT ==> LOG
        MBAT ==> ACT ==> MPOD
        LOG -. "PWM/DIR/STEP + NC KW12 Limits + Opt. VL53L4CD ToF" .-> MPOD
    end

    BASE -. "Pinch-Free Rear Spiral-Wrapped Umbilical: GND + CAN-FD + USB + E-Stop Sense" .-> LOG
```

---

## 1. Critical Electrical Safety Rules (Read Before Power-On!)

1. **NEVER Use an AC TRIAC SSR (`SSR-40DA`) on `24 V DC` Mobility Power:** TRIAC/AC solid-state relays latch ON permanently on DC! Always use the specified **`24 V 80 A` `JD2912` electromechanical automotive SPST-NO DC E-Stop relay** with pre-wired `12 AWG` harness, `1N5408` coil flyback diode, and `1.5KE33CA` `33 V` bus TVS (mounted in Bay 4R-L, paired with the rib-bolted Bay 4R-U `4-Way` blade fuse + `XH-M609` LVC L-shelf).
2. **NEVER Connect Raw `25.6–29.2 V` Battery Voltage to Any MCU `VIN` Pin:** Always feed the Mobility Control MCU (`STM32 Nucleo-G474RE/G431RB` or `UNO R4 WiFi`) exclusively from the wide-input **`9–36 V → 5.0 V / 5 A` regulated buck** (`Leg A`), which stays energized when E-Stop trips so telemetry, CAN-FD heartbeat, and `KW12` limit-switch state stay live!
3. **Use the Right CC/CV LiFePO4 Charger & Current Limit on Every Pack (See Section 2 Below!):** Torso `4S` (`12.8 V`) packs charge via the rear `5.5 × 2.1 mm` barrel jack with a dedicated **`14.6 V` `4S` LiFePO4 CC/CV charger capped at `≤ 4–5 A`** (even if the pack supports `1C` `18 A`, standard barrel jacks overheat above `5 A`!). The mobile base `8S` (`25.6 V`) pack charges through its own factory BMS charge lead routed via the rear `34 × 24 mm` rubber grommet (`IEC 3-Pin` / factory plug) with a **`29.2 V` `8S` LiFePO4 CC/CV charger (`≤ 5–8 A` matched to connector)** after pressing E-Stop and flipping the **`30 A` DC Breaker OFF** — **never plug a `29.2 V` (`8S`) mobility charger into a `14.6 V` (`4S`) torso battery plinth!**
4. **Pre-Set Every `LTC3780` Regulator Unloaded BEFORE Connecting Servos:** Calibrate all three `LTC3780` boards in `plinth_dcdc` to exactly **`12.00 V`** (and `5 V 5 A` buck to **`5.05 V`**) with a multimeter before plugging in any `ST3215-HS`, `STS3095`, or `STS3215` servo.
5. **Respect `244 mm` Chimney Separation & Dedicated Front-Left Scissor Wire Grommets:** Route `24 V` motor/lift power exclusively up the **Right Power Chimney `(+122, +145)`**, main signal umbilical down the **Left Signal Chimney `(-122, +145)`**, and drop the scissor `VL53L4CD` height ToF (`(-70, -173)`) and horizontal NC `KW12` lower/upper limit switch pairs (`(-102, -162)` & `(-148, +18)`) straight through the aligned front-left deck grommets into Bay 2L MCU!
6. **Low-Cost `mcu_core` 100% 3DP Note:** Keep the `2 ×` right-angle `5 V` power-blocking USB-A adaptors (`adaptor_{base,lid}.3mf`) on Hub `USB1`/`USB2` when building `mcu_core` so the hub never back-powers a switched-off board.

---

## 2. Battery Charging Harnesses & Safe Charging Procedures (Robot Torso `4S` & Mobile Base `8S`)

| Parameter | Robot Torso Plinth (`batt #1` / `batt #2`) | Mobile Base (`180 mm` Lower Battery Bay) |
|---|---|---|
| **Pack Chemistry & Nominal Rating** | `4S` LiFePO4 · `12.8 V` nom · `18–24 Ah` `3C` (e.g., Pro-Range `32650` `4S3P` `18 Ah` `145 × ~105–110 × 75 mm`, `XT60` + `DC jack` / `5-pin JST-XH`, `≥ 40 A` BMS) | `8S` LiFePO4 · `25.6 V` nom · `24–30 Ah` `2C–3C` (e.g., Robu `32650` `8S4P` `24 Ah` `152 × 145 × ~150 mm` or `≤ 148 × 210 × 152 mm` `30 Ah`, `XT90` + native `IEC 3-Pin` / BMS charge plug) |
| **Max Pack Envelope & Wire Clearance** | **`≤ 174 × 114 × 76 mm`** (`78.9 mm` floor-to-rim; **`+29–38 mm` open `+X` side room** for `145 mm` packs; `+3.9 mm` top to flush rim / `+5.4 mm` to overhead `M3` heads) | **`≤ 152 × 145 × 150 mm`** (`24 Ah` primary) or `≤ 148 × 210 × 152 mm` (`30 Ah`) w/ **`29.0 mm` top + `32.5 mm` rear wire room** |
| **Charging Harness & Rear Port** | Rear `M8` **`5.5 × 2.1 mm` barrel jack** (`X = +76`, clamped by `dc_jack_clamp.3mf`) → **`7.5 A` inline blade fuse** → pack's separate BMS charge port *(w/ silicone dust cap; add `10SQ045` Schottky only if common-port BMS)* | **Factory native BMS charge lead** routed uncut through rear T-wing **`34 × 24 mm` rubber grommet** (NO external `XT60E-M` or `KCD4` switch in `24 V` path!) |
| **Required Charger Spec** | Dedicated **`14.6 V` (`4S` LiFePO4 CC/CV)** charger | Dedicated **`29.2 V` (`8S` LiFePO4 CC/CV)** charger |
| **Safe Max Charge Current** | **`≤ 4–5 A`** via `5.5 × 2.1 mm` barrel jack *(even if pack allows `1C` `18 A`, barrel jacks overheat above `5 A`!)* | **`≤ 5–8 A`** matched to native plug rating (`IEC 3-Pin` / `XLR` / `GX16`; never push `1C` `24–30 A` through a `5–10 A` charge connector!) |
| **External `XH-M609` LVC Setting** | Cutoff **`11.2 V`** (`2.80 V/cell`) · Reconnect **`12.4 V`** *(ahead of typical `10.6 V` BMS hard cutoff)* | Cutoff **`21.6 V`** (`2.70 V/cell`) · Reconnect **`23.6 V`** *(ahead of `21.2 V` BMS hard cutoff)* |
| **Pre-Charge Switch / Breaker State** | **`SW1 = OFF`** (center = 100% power cut) *(or `SW1 = WALL` to run tethered while charging isolated pack!)* | **1. Press `Ø40 mm` E-Stop → 2. Flip `30 A` DC Breaker `OFF`!** |

### 2.1 Robot Torso Battery Plinth (`86 mm` `batt`) — Orientation, Wire Routing & Charging Notes

1. **Orient the `≤ 76 mm` Axis Vertically (`Z`) & Route ALL Cables Out `+X` (Right):**
   - For a `4S3P` `32650` `18 Ah` pack (`~145 × 105–110 × 75 mm`), lay the **`75 mm` axis vertically (`Z`)** so the pack fits cleanly below the `78.9 mm` flush tier rim (`+3.9 mm` to rim / `+5.4 mm` to overhead `M3` heads). Verify on arrival that the wrapped pack height is `≤ 76 mm`.
   - Point the pack's **`XT60` discharge** and **DC-jack / `5-pin JST-XH` charge leads toward `+X` (right)**, where there is **`29–38 mm` of open bend clearance** right next to `tray_batt_ctrl`, single front `SW1` (`X = +76`), and the rear `XT60E-M` (`X = +42`) / `M8` DC jack (`X = +76`). **NEVER fold thick `12 AWG` `XT60` wires across the top of a `75 mm` pack!**
   - Secure the pack with thin **`~1.5–2.0 mm` Velcro straps** anchored to `3 × batt_grid_clamp.3mf`, and use **low-profile / button-head `M3` screws** on the underside of the floor plate directly above (`dcdc` or `batt #1`) for maximum vertical clearance.
2. **Respect the `5 A` Barrel-Jack Thermal Limit (`14.6 V 4–5 A` LiFePO4 CC/CV Charger):**
   - Standard `5.5 × 2.1 mm` barrel jacks are rated **`5 A` continuous max**. Even when a `18–24 Ah` pack specifies `1C` (`18 A`) charging, use a **`14.6 V` `4–5 A` LiFePO4 CC/CV charger** (~4–5 hr full charge) through the rear barrel jack.
   - **Never** use a `12 V` lead-acid charger, a `3S` Li-ion charger (`12.6 V`), or an unregulated `12 V` bench power supply without CC/CV current limiting.
   - *(Optional faster `8–10 A` charging: ONLY charge directly through the pack's `XT60` connector if the battery manufacturer explicitly confirms a **common-port BMS**; separate-port BMS packs must charge strictly via their dedicated charge lead.)*
3. **Single-Rocker `SW1` (`BATT — OFF — WALL`) Behavior & Dual-Battery Charging (`batt #1` + `batt #2`):**
   - **`SW1` (`KCD4-203` `ON-OFF-ON` at `X = +76`) is a cold break-before-make selector:** `BATT` powers from the `4S` pack, center **`OFF`** guarantees 100% power disconnect, and `WALL` powers from the rear `XT60E-M` (`12 V` SMPS; if no wall cable is connected, `WALL` also turns the robot OFF). Because break-before-make opens the bus for `5–20 ms`, **switching between `BATT` and `WALL` causes a power cycle — always shut down Linux cleanly before flipping `SW1`!**
   - To charge, set **`SW1 = OFF`** (or **`SW1 = WALL`** to run tethered off the SMPS while the isolated `4S` battery charges silently through the rear `7.5 A`-fused barrel jack!) and connect the `14.6 V 4–5 A` charger. Re-fit the silicone dust cap on the barrel jack when unplugged.
   - Charge **`batt #1` and `batt #2` independently** (two separate `14.6 V 4–5 A` chargers or one at a time) — **never parallel two `4S` packs** at different states of charge!

### 2.2 Mobile Base (`8S` `25.6 V` `24–30 Ah`) — Native Charging Harness & Safe Charging Procedure

1. **Use the Battery's Native BMS Charge Lead Through the Rear Rubber Grommet:**
   - Route the battery's **factory native charging plug** (`IEC 3-Pin` / factory BMS charge lead) intact through the T-rear `34 × 24 mm` rubber grommet using the `180 mm` bay's `29.0 mm` top and `32.5 mm` rear wire clearance. Keep any `9-pin JST-XH` balance connector capped/insulated inside the bay for periodic cell-voltage checks.
   - Do **not** cut off the factory charge plug to fit a low-current barrel jack or wire a `KCD4` rocker switch into the high-current `24 V` path.
2. **Mandatory 4-Step Safe Charging Sequence (Breaker-OFF Rule):**
   1. **Press the rear `Ø40 mm` E-Stop** (opens the `24 V 80 A` `JD2912` relay, isolating wheel drives and scissor lift).
   2. **Flip the rear `30 A` Switchable DC Breaker to `OFF`** — disconnects the entire `24 V` robot bus (both Leg A logic buck and Leg B actuators) from the `29.2 V` charging voltage and guarantees the base cannot move while tethered.
   3. **Connect a dedicated `29.2 V` (`8S` LiFePO4 CC/CV) charger** (`≤ 5–8 A` matched to the native charge connector rating — never a `24 V` lead-acid charger with float/equalize mode, and never a `6S`/`7S` Li-ion charger!).
   4. Wait for the full-charge LED, **unplug the charger**, and ONLY THEN flip the `30 A` DC breaker `ON` and release E-Stop.
3. **Color-Label Every Rear Charge Port (3-Domain Anti-Mixup Guardrail):**
   - Permanently tag torso rear jacks **`14.6 V 4S LiFePO4 · MAX 5 A`** and the mobile base rear grommet plug **`29.2 V 8S LiFePO4 ONLY · BREAKER OFF TO CHARGE`** so a `29.2 V` charger is never plugged into a `12.8 V` torso battery plinth!

---

## 3. Pre-Build Builder & Bench Bring-Up Notes (Keep in Mind While Building!)

### 3.1 `AM-ARM200` 2-Zone Parallel Power Trunk (Do NOT Daisy-Chain All 7 Servos Through `J1`!)
- **Why:** Under a `1 kg` reach, one `AM-ARM200` arm (`3 × STS3095` + `4 × STS3215`) draws **`8–12 A` continuous** (`14 A` peak at `LTC3780`), while stock Feetech `5264-3P` (`2.54 mm`) connector pins are rated only **`~3 A` continuous**. Routing all 7 servos serially through `J1`'s connector/PCB overheats `J1`'s pins and causes ground-bounce `1 Mbps` UART dropouts on `J4–J7`.
- **How to wire each arm (`AM2-003`, zero CAD changes):** Keep **`DATA` daisy-chained** (`< 5 mA`), and split **`+12 V` / `GND`** in parallel from the `14 AWG XT60` inlet behind `J1` (`am200_base` rear cavity) with a **`1000 µF / 25 V` low-ESR capacitor** across `+12 V / GND`:
  1. **`18 AWG` direct pigtail → `J1` (`STS3095` Pan):** `1–3 A` isolated.
  2. **`18 AWG` direct silicone pair → `J2` (`STS3095` Shoulder):** `3–6 A` isolated (highest static torque joint — never passes through `J1`!).
  3. **`16 AWG` silicone trunk up upper arm → `J3` (`STS3095` Elbow):** `2–4 A` directly on `J3`, then tap into the **stock `22 AWG` daisy chain for `J4 → J5 → J6 → J7`** (`4 × STS3215`, only `~2–4 A` combined).

### 3.2 Head Ceiling Fans (`2 × Noctua 5 V` 4-Pin PWM — No Separate Head Fan Controller)
- The `EMC2101` fan controller lives only in **`plinth_dcdc`** (`2 × 6015` `12 V` fans). Inside `ard_head`, the `2 × 4010/4020` `5 V` 4-pin PWM fans (`ARD-007`) have built-in PWM switching: wire `+5 V`/`GND` directly to `Arduino UNO Q`'s `5 V` rail (`~100 mA` total) and tie both Blue `PWM` leads to one `STM32U585` `25 kHz` PWM pin (`30–50%` duty = `< 10–12 dBA`), or leave `PWM` disconnected for a fail-safe `100%` direct-DC fallback (`~19.6 dBA`). Always route twisted leads down the left **`X = -48 mm`** cable-tie lane (`> 75 mm` from floor `BNO085`).

### 3.3 Recommended Zero-Waste Phased Bring-Up Order & Bench Tolerance Checks
1. **Test Prints Before Full Batch (`~2 hrs`):**
   - Print **one `cheek_19mm_bottom_left.3mf`** first and test-fit your actual `3.0 mm` birch/acrylic panel batch (`2.8–3.25 mm` sheet variance vs. `3.35 mm` cheek slots) before printing all `8` cheeks.
   - If building the scissor lift, print **`lift_pinion_16t.3mf` + `lift_wheel_40t.3mf`** first to verify smooth gear mesh on the `NEMA 23` / `TR12×2` shafts.
2. **Stage 1 — Core Desktop Stack Smoke Test:**
   - Trim all `LTC3780` outputs unloaded to **`12.00 V`** and `5 V 5 A` buck to **`5.05 V`**.
   - With `SW1 = OFF` (center) and an external PC plugged into USB Hub `IN2`, confirm `UNO Q` & `ESP32-P4` `5 V` rails measure **`0.0 V`** (zero USB VBUS back-powering!).
   - Check the shielded `3.5 mm` Head→SBC stereo audio cable for ground-loop hum (keep an inexpensive `$4` inline `3.5 mm` TRS ground-loop isolator handy if needed).
3. **Stage 2 — Single `AM-ARM200` Bench Load Test:**
   - Build and wire **ONE** arm first using the 2-Zone Parallel Power Trunk above; test `1 Mbps` UART stability, PETG clevis stiffness, and `J2` thermal rise at `500 g → 1 kg` before printing/building the second arm.
4. **Stage 3 — Mobile Base on Blocks & Unloaded Scissor Lift:**
   - Lift the mobility base **off the floor on blocks** before first power-on: verify `JD2912` E-Stop cuts `24 V` motor power cleanly while Leg A `5 V` keeps `Nucleo-G4`/`UNO R4`, `BNO085`, and `INA226` live.
   - Tune `ZS-X11H` `VR` RC-filter (`10 kΩ + 1 µF`) `min_pwm_deadband` and verify zero-speed `ZF` reverse interlock (`≤ 0.35 rad/s`) with wheels free-spinning in air.
   - Tune both horizontal `KW12` scissor limit switch snap points (`0.0 mm` `bed` & `361 mm` max) using the `±3.5 mm` slotted `M3` holes unloaded before bolting the 5-tier torso on top.

---

## 4. Workbench Visual Circuit Reference Guides

- **Core Hybrid Power Base & Plinth Distribution:** ![Core Power Base Visual Circuit](images/visual_circuit_power_base.png)
- **Switch & Multi-Tier Plinth Harness:** ![Power Switch and Plinth Wiring](images/power_switch_and_plinth_wiring.png)
- **Flagship `ard-mod` Head Reference (`72 mm` Stereo `IMX219` + Media Carrier):** ![ard-mod Head Visual Circuit](images/visual_circuit_ard_head.png)
- **Low-Cost `mcu_core` Head Reference (`ESP32-P4-NANO` + `4.3"` LCD):** ![mcu-mod Head Visual Circuit](images/visual_circuit_mcu_head.png)
