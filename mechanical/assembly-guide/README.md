# CotBot™ `v02.00` — Zero-Deadlock Mechanical Assembly Guide

Author: **Mandeep Singh Bhatia** (Founder, `sci.engineer™`)  
Follow these stages in order — every screw, captive nut, and cable tunnel has unobstructed tool access when built in this sequence.

- **Configuration-Specific Markdown Schematics (Mermaid Graphs, Pinouts & Fuses):** [`../schematics/README.md`](../schematics/README.md)
- **3-Domain Power Isolation, Charging Harnesses & Bench Bring-Up Notes:** [`wiring-and-electronics.md`](wiring-and-electronics.md)
- **Fastener & Heat-Set Insert Reference:** [`../cots-parts/fasteners-and-inserts.md`](../cots-parts/fasteners-and-inserts.md)

> **Pre-Build Bench Notes (Read Before Batch-Printing or Powering On — Details in [`wiring-and-electronics.md`](wiring-and-electronics.md)):**
> 1. **Test-Print First:** Print **1× `cheek_19mm_bottom_left.3mf`** against your actual `3.0 mm` laser-cut panel batch (`2.8–3.25 mm` sheet variance vs. `3.35 mm` cheek slots) and (for Mobile) **`lift_pinion_16t` + `lift_wheel_40t`** gear mesh before batch-printing.
> 2. **`AM-ARM200` Parallel Power Trunk (`J1–J3`):** Do **NOT** power all 7 servos serially through `J1`'s `5264-3P` (`3 A`) pins (`8–14 A` combined load!). Keep `DATA` daisy-chained, and run parallel `18 AWG` (`J1`/`J2`) + `16 AWG` (`J3`) power feeds + a `1000 µF / 25 V` cap from the arm base `XT60` tap (stock `22 AWG` daisy chain is fine for light wrist/gripper `J4–J7`).
> 3. **Phased Bring-Up:** Smoke-test **Core stack** (`12.00 V` trim + `0 V` USB VBUS check) → bench load-test **1× `AM-ARM200`** (`500 g → 1 kg`) → test **Mobile Base on blocks off the floor** (`JD2912` E-Stop, `ZS-X11H` `VR` RC-filter & zero-speed `ZF` reverse, unloaded scissor `KW12` slot tuning) before final integration!

---

## Stage 1 — Unified-Grid Hybrid Quiet Base & 3-Piece Pan Drive Cartridge (Zero Shell Brass Inserts!)

1. **Pre-load Captive Steel Hex Nuts (No Soldering Iron Needed on Cheeks!):**
   - Drop **`6 × DIN 934 M5`** and **`14 × DIN 934 M3`** steel hex nuts into the captive pockets of `hybrid_base_cheek_left.3mf` & `hybrid_base_cheek_right.3mf`.
   - Drop **`8 × DIN 934 M3`** steel hex nuts into `pan_cartridge_body.3mf`.
   - Press **`4 ×` straight-down `M3` brass inserts** into the overhang-free `base_front_sensor_bar.3mf` (`0.00 g` supports).
2. **Assemble the Zero-Deadlock 3-Piece Pan Drive Cartridge (Outside the Base!):**
   - Press lower `6808-2RS` into `pan_cartridge_body.3mf` (`Ø52.35 mm` vertical seat) and upper `6808-2RS` into `pan_upper_bearing_cap.3mf`.
   - Sandwich laminated `base_top_lower.dxf` + `base_top_upper.dxf` (`±135°` pan-stop arc slot) between `pan_cartridge_body` and `pan_upper_bearing_cap` using `6 × M3 × 12 mm` SHCS + `1 × M3 × 10 mm` center bridge tie bolt.
   - Bolt the pan **`ST3215-HS` (`ID 1`)** onto `pan_servo_plate.3mf` (`4 × M2 × 8 mm` SHCS), press `pan_pinion.3mf` (`32 T`) onto its horn (`4 × M2 × 6 mm` SHCS), then slide `pan_servo_plate`'s shear tenon into `pan_cartridge_body` and lock outboard at `X = 89.0 mm` (`2 × M3 × 12 mm` SHCS). *(Outboard bolting guarantees zero assembly deadlock!)*
3. **Slide & Lock Quiet Base Panels (`3.0 mm` Laser-Cut):**
   - Slide **`common_panel_base_grid.dxf`** (`75 × M3` `20 × 20 mm` universal floor), `base/panel_front.dxf` (clean solid acoustic baffle — zero rockers, zero speakers, zero fans!), and `base/panel_back.dxf` into the `3.0 mm` cheek slots and lock with `14 × M3 × 10 mm` screws.
   - Mount `tray_base_hub` (`USB-HUB-4U`), `tray_base_ctrl` (`Waveshare ESP32-P4-Core-DEV-KIT` + `74AHCT126` 3-bus servo perfboard), `tray_base_eth` (`USB3-GbE` → rear `D-Series RJ45`), `tray_base_usb_clamp` (rear host-override USB ext), `base_molex_bezel` (`2 ×` rear 4-pin Molex), and `base_front_sensor_bar` (`2 × INMP441` stereo mics @ `112 mm` baseline + opt. `HLK-LD2420` radar), then bolt the completed top deck + Pan Cartridge down (`6 × M5 × 20 mm`).

![CotBot Modular Configurations](images/modular_configurations.png)

---

## Stage 2 — Unified-Grid Hybrid Plinths (`plinth_bottom_cover`, `sbc`, `dcdc`, `batt`)

All four active torso tiers share the **EXACT SAME `common_panel_base_grid.dxf`** (`75 × M3`) floor and `0.00 g`-support cheeks:
1. Drop **`6 × DIN 934 M5`** + **`14 × DIN 934 M3`** steel hex nuts (`10 × M3` on `19 mm` `plinth_bottom_cover`) into the Left & Right cheek prints (`cheek_{90,86,78,19}mm_{left,right}.3mf`).
2. Slide `common_panel_base_grid.dxf` (or `plinth_bottom_cover/panel_base.dxf`) + matching `panel_front.dxf` and `panel_back.dxf` into the cheek slots and tighten `M3 × 10 mm` panel locks.
3. Populate each tier's support-free grid trays (`M3 × 8` straight into the `20 × 20 mm` floor):
   - **`sbc` (`90 mm`):** Press `8 ×` straight-down `M3` inserts into overhang-free `sbc_speaker_enclosure.3mf` (twin `52 mm` `4 Ω 5–10 W` speakers + open `30 × 44.6 mm` center intake duct), mount `tray_sbc_amp` (`12 V TPA3110`), `tray_sbc_dcdc` (Buck-Boost DC-DC), and optionally `tray_sbc_grid_adapter` + `sbc_tray_*` + rear `4010` fan + dual Pmods.
   - **`dcdc` (`78 mm`, Consolidated Active-Cooled Arm/Core Power — `-54 mm` lower CG!):** Mount `3 × tray_dcdc_ltc` (`90°` parallel-airflow `LTC3780` calibrated unloaded to `12.00 V`), `tray_dcdc_5v_buck` (`5.05 V`), `tray_dcdc_pwm` (`EMC2101`), `2 × 6015` front intake fans (`X = ±45 mm`), and `2 ×` rear `XT60E-M` arm outlets (`X = ±68 mm`).
   - **`batt` (`86 mm`, ONLY tier with a front rocker!):** Mount single **`SW1`** (`KCD4-203` `ON-OFF-ON` `BATT / OFF / WALL XT60` at `X = +76`), `25 A` blade fuse + `10SQ045` diode, rear `XT60E-M` direct wall inlet (`X = +42`) + `DC-099` barrel charge jack (`X = +76`, `7.5 A` inline blade fuse + rubber dust cap directly to pack's separate BMS charge port). For tethered desktop/tabletop builds leave the battery bay empty; for cordless builds drop in the `4S 18–24 Ah` LiFePO4 pack + `batt_grid_clamp ×3` + `tray_batt_ctrl` (`LVC/MOSFET + INA226`).
4. Stack tiers bottom-to-top using **`6 × M5 × 20 mm` SHCS + `DIN 125` M5 washers** per seam. *(On a desk, bolt `plinth_bottom_cover` under `batt #1`; on Tabletop or Mobile `AM-ARM200`, omit `plinth_bottom_cover` and bolt `batt #2` straight onto `plinth_mobility` using `8 × M5 × 20 mm` SHCS!)*

---

## Stage 3 — Support-Free `neck_yoke`, Rodless Tilt Drive & Flagship `ard-mod` `72 mm` Stereo Head

1. **Press Inserts & Load Captive Nuts in `common/head_rear.3mf`:**
   - Press ONLY **`6` straight-down vertical `M3` brass heat-set inserts** into the wide-open flat rear wall (`4` compute bay + `2` upper tie saddles).
   - Drop/slide **`6` (or `14` with dual `4010/4020` ceiling fans) `DIN 934 M3` steel hex nuts** into the overhang-free floor & ceiling side-wall pockets (`45°` pointed-gable detents).
2. **Mount `neck_yoke.3mf` (`0.00 g` Supports, Teardrop `Ø52.28 mm` Bearing Seats):**
   - Press `pan_wheel_hub.3mf` (`32 T`) + `pan_inner_spacer` through the twin `6808-2RS` pan bearings, route the head cable bundle (`USB-C` + `12 V` + `CAN-FD` + shielded `3.5 mm` stereo line-out) through the hollow bore, and bolt `neck_yoke` + `pan_clamp_ring` down (`4 × M3 × 12 mm` SHCS).
   - Drop `2 × DIN 934 M2` hex nuts into the earcup-side crown pockets, press both `6808-2RS` tilt bearings into the teardrop seats, and bolt on symmetric `bearing_crown_cover.3mf` (`×2`, `M2 × 10 mm` SHCS — `0.30 mm` sub-flush!).
   - Bolt `tilt_servo` (`ST3215-HS`, `ID 2`) to `yoke_cover.3mf` (`4 × M2 × 6 mm`) with `tilt_pinion.3mf` (`16 T`, **`4 × M2 × 12 mm` SHCS — exact `12 mm`!**).
3. **Join Flagship `ard-mod` Head (`Arduino UNO Q` + Media Carrier ONLY):**
   - Bolt `tilt_wheel.3mf` (`36 T`, `4 × M3 × 4` short inserts) and `tilt_hub_left.3mf` (`4 × M3 × 4` short inserts) from inside `head_rear`, mount `head_floor_tray_imu` (`BNO085/BNO086`), dual quiet `4010`/`4020` `5 V` PWM ceiling fans (`123–140 mm` clear of floor IMU), and `ard_tray_uno_q_media` + `2 × ard_uno_q_clamp_clip` (`Arduino UNO Q` + Media Carrier `ASX00083` ONLY — Breakout Carrier eliminated!).
   - Install the `5"` `5-DSI-TOUCH-A` LCD (`4 × ard_lcd_clip`), symmetric **`72 mm` stereo `IMX219`** (`X = ±36 mm`), dead-centered `VL53L5CX` ToF (`X = 0`) on `ard_sensor_bar`, and twin `Ø5 × 2 mm` N52 magnetic privacy shutters (`ard_camera_shutter ×2`) into `ard_head_front.3mf` (clean chin — no chin mics/radar!), route cables through hollow `tilt_hub_left`, and close clamshell (`4 × M3 × 8 mm`).

![Pan-Tilt Limiting Mechanism](images/pan_tilt_limiting_mechanism.png)
![Tilt Cable Routing](images/tilt_cable_routing.png)

---

## Stage 4 — 2-Deck Diff-Drive Mobility Base (`Z = 230 mm`, `180 mm` Bay, Zero Bending!)

1. **Countersink Flush Faces (5 Seconds/Hole w/ `90°` Bit):**
   - Countersink ONLY the top face of `mobility_sensor_deck.dxf` (`4` corner pillars, `4` rib gussets, `16` caster risers, `8` diff-anchor top ears) and bottom face of `caster_mount_plate.dxf` (`×4`, `4 × M5` inner holes each). *(`mobility_upper_deck.dxf` needs **ZERO** countersinking!)*
2. **Build Lower Power & Drive Bay on `mobility_lower_deck_diff.dxf`:**
   - Drop `chassis_long_rib.dxf` (`×2`, `180 mm` tall w/ **`63`-hole `20 × 20 mm` M3 vertical rack-mount grid** & widened `76 × 136 mm` battery wire window) into the `8` mortise slots and bolt **`4 ×` lower `2020` die-cast 90° corner gussets** outboard (`8 × M5 × 12` + nylocs).
   - Bolt **`4 × 180 mm` COTS `2020` corner pillars** from beneath `mobility_lower_deck` (`4 × M5 × 16` SHCS into tapped end-cores, or `M4` thru-rod fallback).
   - Bolt `chassis_front_bulkhead.dxf` (opt. `80 mm` `24 V` fan w/ `4 × M4 × 35` + nylocs) and T-shaped `chassis_rear_bulkhead.dxf` (`Ø40 mm` NC E-Stop, `30 A` switchable DC breaker, and **`34 × 24 mm` rubber-grommeted native battery charge-port pass-through** — zero `XT60E-M` or `KCD4` switch!) into the outer `2020` corner-pillar T-slots (`8 × M5 × 12` + T-nuts).
   - Bolt `battery_clamp_{fl_rr,fr_rl}.3mf` (`8 × M5 × 16`) for the rear-biased **`25.6 V 24 Ah 8S4P` (`152×145×~150 mm`, `29.0 mm` top + `32.5 mm` rear wire clearance)** or compatible `≤ 148×210×152 mm` `30 Ah` LiFePO4 pack, plus `front_antitip_bumper_ski.3mf` (`4 ×` recessed `M5 × 20`).
   - Bolt the **5 lower-deck modular `mob_tray_*.3mf` plates** (`4 × M3 × 12` + nylocs each — `100%` clear of every swivel caster's `360°` sweep!):
     - **Bay 1 `(0, -170, 52 mm)`:** `mob_tray_imu_bno085` (deterministic Base `BNO085` IMU, arrow facing `-Y` forward; alt `mob_tray_imu_universal`)
     - **Bay 2L:** `mob_tray_mcu_nucleo_g4` (`STM32 Nucleo-G474RE/G431RB` + `TJA1051T/3` CAN-FD; alt `mob_tray_mcu_uno_r4` / `universal`)
     - **Bay 2R:** `mob_tray_drv_zsx11h` (`2× ZS-X11H` / `JYQD` Hall BLDC drivers; alt `mob_tray_drv_tb6600_dual` / `foc_universal`)
     - **Bay 4L:** `mob_tray_lift_tb6600` (`TB6600` scissor lift stepper driver)
     - **Bay 4R 2-Tier Rib-Rack Power Corridor:** Lower **`mob_tray_power_ina226`** on deck (`9–36 V → 5.0 V/5 A` buck + **`24 V 80 A` `JD2912` DC E-Stop relay w/ pre-wired `12 AWG` socket** + `INA226` `50 A` shunt) + Upper gusseted L-shelf **`mob_tray_power_upper_protect_fuse`** bolted straight to `5 mm` Al `chassis_long_rib_right` via **`5 × M3 × 12` + nylocs** at `Z = 115 mm` (`4-Way` blade fuse block + `XH-M609` LVC + `XT90/WAGO` saddle — zero flimsy standoffs, `+69 mm` above casters, height-adjustable in `20 mm` steps!). Add `mob_tray_rib_shelf_universal` on either rib for custom boards!
3. **Bolt Swivel Casters & Compliant Rocker Diff-Drive Pods:**
   - **Casters (`×4`):** Bolt `caster_mount_plate.dxf` UP into the `45°`-rotated paired **`125 mm` COTS `2040` risers** (`4 × DIN 7991 M5 × 16` flush CSK), then bolt `Ø75 mm` swivel casters onto the flat underside (`4 × M6 × 16` + nylocs).
   - **Option 1 Primary Compliant Rocker BLDC Hub Pods (`×2`):** Press `2 × 608-2RS` bearings into each `diff_rocker_arm` pivot; bolt **`2 ×` stacked `5.0 mm` metal `hub_axle_clamp.dxf` plates** (`4 × M6 × 35` + nylocs per side) clamping each `6"–6.5"` (`Ø165 × 48 mm`) BLDC hub motor's `Ø16 mm` D-flat axle; pivot onto `diff_rocker_anchor` with `M8 × 70` + `2 × M8` shim washers, seat ISO `Ø20 × 50 mm` blue die spring + droop bolt, and bolt open ears to `mobility_lower_deck` (`8 × M6 × 20`). *(Swappable Option 2: bolt `nema23_rocker_{anchor,arm}` + `lift_pinion_16t` + `wheel_gear_50t` + `6"` PU wheels on the exact same deck holes!)*
4. **Close `mobility_sensor_deck.dxf` (`Z = 230 mm`):**
   - Lower `mobility_sensor_deck` onto the `chassis_long_rib` top tabs and fasten all **`32` flush CSK bolts**. Standalone Mobile Base stops here with a `360°`-open `20 × 20 mm` M3 grid!

---

## Stage 5 — `60 mm` Sensor Mezzanine + Zero-Bending Motorized Double-X Scissor Lift

1. **Bolt `6 × 60 mm` `2020` Mezzanine Standoffs & `mobility_upper_deck.dxf`:**
   - Bolt `6 × 60 mm` COTS `2020` standoffs (`4` outboard `@ ±218, ±125` + `2` middle `@ ±136, 0`) onto `mobility_sensor_deck` (`6 × M5 × 16`), lower `mobility_upper_deck.dxf` on top, and secure (`6 × DIN 912 M5 × 16` SHCS — sky-open access, zero countersinking!).
2. **Assemble Lower Guide Plates, `TR12×2` Drive, Horizontal `KW12` Limits & Opt. ToF:**
   - Slot `scissor_guide_plate_lower.dxf` (`×2`) into `mobility_upper_deck` and back with `2 × 380 mm` `2020` extrusions (`20 × M5 × 12` + T-nuts).
   - Bolt `KP001` blocks + `lift_nema23_bracket.3mf` (`8 × M6 × 20`); assemble `TR12×2` (`300 mm`), `tr12x2_nut_crosshead`, twin `51101` thrust bearings, `M12` collar, `lift_wheel_40t.3mf` (`2 ×` captive `M4` hex nuts + set screws), and **`NEMA 23` `2.2–2.4 N·m` stepper** (`4 × M5 × 16`) carrying `lift_pinion_16t.3mf` (`1 ×` captive `M3` hex nut + set screw).
   - Bolt **`2 × lift_limit_switch_bracket.3mf`** (`4 × M3 × 12` + nylocs) along `X = -125 mm` holding both `KW12` switches horizontally on the `2040` extrusion's solid lower aluminum land (`Z = 340.3..346.7 mm`, completely below the `6 mm` T-slot): **Lower (`bed`, `0.0 mm`)** at `Y_face = -171.2 mm` (`0°` rot, `+4.5 mm` wide-open daylight ahead of `desk 50 mm`, clicks right at `bed = 0.0 mm`), **Upper (`361.3 mm`, clearing full `355 mm` `high_shelf`)** at `Y_face = -4.5 mm` (`180°` rot). Mount `2 × KW12` switches (`4 × M2 × 12` + `DIN 934` M2 nuts, wired **NC**) and drop their leads straight through the nearby `12 × 10 mm` grommets at **`(-102, -162)`** & **`(-148, +18)`** into Bay 2L MCU! Optional `VL53L4CD` height ToF (`lift_tof_bracket` + `lift_tof_target`) drops straight through **`(-70, -173)`**!
3. **`2040` Crossbeam, Double-X Trusses & `scissor_mount_plate.dxf`:**
   - Bolt `tr12x2_nut_crosshead` UP into `310 mm` `2040` crossbeam (`4 × M5 × 14`), cap both ends (`4 × M5 × 16`), seat `Ø10 mm` stub pins, assemble `8 × scissor_bar_320mm.dxf` + `8 ×` bronze thrust washers + `4 × 6000-2RS` rollers + `26 × Ø10 mm` lock-collars, add `scissor_guide_plate_upper` + `2 × 380 mm` `2020` backbones, and bolt `scissor_mount_plate.dxf` down (`10 × M5 × 12` CSK + T-nuts).

---

## Stage 6 — `plinth_mobility`, Unified `+210 mm` Arm Towers & Dual `AM-ARM200`

*(100% IDENTICAL on BOTH Mobile Scissor Platform AND Single-Plate `600 × 330 mm` Tabletop Rig!)*
1. Bolt **`plinth_mobility.3mf`** onto `scissor_mount_plate.dxf` (or `tabletop_am200_baseplate_600x330.dxf`) with **`12 × M6 × 20` SHCS + nylocs**.
2. Assemble Left & Right **Unified `+210 mm` Bolted `2020` Arm Wing Pedestal Towers**: seat bottom `arm_riser_collar.3mf`, insert `4 × 205 mm` COTS `2020` extrusions + `3` perpendicular `5 mm` shear webs (`arm_riser_web_inner` + `2 × arm_riser_web_cross`), cap with top `arm_riser_collar`, `arm_wing_plate_mobile.dxf`, and `arm_portal_rear_tie_bar.dxf`, and fasten top & bottom (`16 × DIN 912 M5 × 16` SHCS).
3. Stack the 5-Tier Hybrid Torso onto `plinth_mobility` (`8 × M5 × 20` SHCS), bolt Left & Right **`AM-ARM200`** arms onto the wings (`4 × M5 × 16` per arm), connect separate Left & Right `XT60` + `4-pin Molex` harnesses, and wrap the top-to-bottom signal umbilical (`GND + CAN-FD + USB + E-Stop`) in **`Ø12–16 mm` spiral cable wrap** behind the `Y = +165` scissor pivot (`0` pinch!).

---

## Mechanical Durability, Gear Precision, Stability & Power-Off Fail-Safe Notes

Keep these verified mechanical design boundaries in mind during printing, assembly, and lab operation:

1. **Power-Off / Dead-Battery Scissor Fail-Safe (Will NOT Fold or Collapse!):**
   - If the `24 V` battery dies, E-Stop is pressed, the `30 A` breaker trips, or `NEMA 23` loses power, the scissor lift **locks mechanically in place and will NOT drop or collapse**.
   - The **single-start `TR12×2` leadscrew** has a lead angle of **`λ = 3.31°`** against a steel-on-brass friction angle of **`φ ≈ 8.5°–11.3°`** (`> 2.5×–3.4×` self-locking margin), passively holding **`300+ kgf`** on the steel screw + `51101` thrust bearings with **zero motor power and zero load on the 3D-printed `16T`/`40T` gears**.
   - **CRITICAL Hardware Rule:** **NEVER** substitute a multi-start leadscrew (e.g., `TR12×8`) or ballscrew (`SFU1204`) — those WILL back-drive and collapse on power loss! Use standard light grease (not ultra-low-friction PTFE oil) on the single-start `TR12×2` + brass nut.
   - *(Note: Unlike the self-locking scissor lift, unpowered Feetech `STS3095`/`STS3215` arm servos are partially backdrivable under heavy gravity — always park or unload the grippers before powering off so held objects do not droop.)*
2. **Filament Material Rule (NO Plain PLA for Structural Parts!):**
   - Print all load-bearing parts (`diff_rocker_*`, `plinth_mobility`, `arm_riser_collar`, `AM-ARM200` links, `neck_yoke`, and all spur gears) in **dry PETG-HS** (or PETG-CF / ASA). Plain PLA creeps permanently under continuous ISO die-spring tension and `1 kg` shoulder loads.
3. **3D-Printed Gear Accuracy & Real-World Research Precision:**
   - **Mobile Drive (Option 1 Default — BLDC Hubs):** **Zero 3D-printed gears** — direct-drive hubs clamped in `10 mm` (`2× 5 mm`) aluminum `hub_axle_clamp` plates on `4× 608-2RS` bearings.
   - **Scissor Lift (`16T:40T`, `m = 1.5`, `13 mm` PETG-HS, `SF = 3.0×` collapsed / `4.5×` desk):** Intermittent low-speed duty (`~12 s` lift) and zero static holding load; `0.22 mm` backlash absorbs normal FDM tooth variance (`< 0.1 mm` Z reversal play). If the `7.5 g` `16T` pinion ever wears after heavy cycling, swap in 15 min (or drop in COTS Mod-1.5 steel spur gears).
   - **Neck Pan (`1:1`) & Tilt (`2.25:1`, `m = 1.5`):** Head weight (`~1.1 kg`) rides on `4×` `6808-2RS` (`40 × 52 mm`) steel bearings; `0.15 mm` gear backlash gives `~0.3°–0.6°` head play (imperceptible for HRI gaze and stereo vision since cameras, ToF & IMU are rigidly co-mounted in the head).
   - **`AM-ARM200` Arms:** **Zero 3D-printed gears inside joints** (metal-gear `STS3095`/`STS3215` servos). Expect `~2–5 mm` fingertip repeatability (servo backlash + slight PETG clevis flex) — well suited for VLA, imitation learning, MoveIt 2 & visual grasping. Continuous duty sweet spot is **`300–750 g`/arm** (`1.0 kg` peak).
4. **Tip-Over Stability & Indoor Operating Envelope:**
   - Heavy floor-level ballast (`5.25–5.6 kg` rear-biased `24 V` battery + `5 mm` Al decks + hub motors) gives verified braking limits of **`3.86 m/s²` (`0.39 g`, ~`21°` tilt)** in Al / **`3.61 m/s²` (`0.37 g`)** in Ply while collapsed (`bed`), and **`2.58 m/s²` (`0.26 g`, ~`15°` tilt)** in Al / **`2.32 m/s²` (`0.24 g`)** in Ply even raised at `kitchen` with **both arms extended holding `2 × 1.0 kg`** (`d_fwd ≥ 135 mm`), backed by twin front `45°` anti-tip bumper skis.
   - Always enforce firmware **height-aware velocity caps** (`bed/desk ≤ 0.8 m/s`, `kitchen ≤ 0.4 m/s`, `high_shelf ≤ 0.2 m/s` on flat floors only) to avoid high-CG sway (`~1–3 mm` at `1.55 m` height) or threshold snags. Designed for indoor tile, wood, low-pile carpet, and `≤ 18 mm` doorway transitions (not outdoor gravel, curbs, or stairs).
