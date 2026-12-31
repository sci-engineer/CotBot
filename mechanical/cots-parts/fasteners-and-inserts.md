# CotBot™ `v02.00` — Master Fasteners, Captive Nuts & Heat-Set Inserts Reference

Standardized strictly on worldwide metric COTS sizes: **`M2`, `M3`, `M4`, `M5`, `M6`, `M8`** (`M2.5` is eliminated).

> **Zero Shell Brass Inserts on Unified-Grid Hybrid Base & Plinths!** Because `v02.00` uses the **Unified-Grid Hybrid architecture**, **0 brass heat-set inserts** are needed for the core base cheeks, Pan Drive Cartridge, or any modular plinth (`sbc`, `dcdc`, `batt`, `plinth_bottom_cover`) — they all lock cleanly with standard **`DIN 934` steel `M3` & `M5` hex nuts**! Straight-down brass inserts are used ONLY in the shared head/yoke/trays (`common/`, `head-ard-mod/`) plus the two overhang-free `0.00 g`-support audio/sensor parts (`sbc_speaker_enclosure` `8× M3`, `base_front_sensor_bar` `4× M3`).

---

## 1. Brass Heat-Set Inserts (Default `"GENERIC"` Profile)

| Insert Size | Outer Dia × Length | Recommended Hole Size | Where Used | Qty (Core `mcu` / `ard`) | + Dual-Arm Trays |
|---|---|---|---|---:|---:|
| **`M3 × 5 × 5.0 mm` OD** | `5.0 mm` OD × `5.0 mm` L *(Voron/Ruthex `4.6 mm` supported via `INSERT_PROFILE="VORON"`)* | `Ø4.5 mm` | `neck_yoke` (`17`), `pan_wheel_hub` (`4`), **`head_rear` rear wall ONLY (`6` straight-down — side walls use `14` captive M3 hex nuts!)**, `ard_head_front` (`14`), `sbc_speaker_enclosure` (`8`), `base_front_sensor_bar` (`4`), board trays (`10–18`) | **`51`** / **`63`** | `+0` |
| **`M3 × 4 × 5.0 mm` OD** *(short!)* | `5.0 mm` OD × **`4.0 mm` L** | `Ø4.5 mm` | `tilt_hub_left` (`4`) & `tilt_wheel` (`4`) thin flanges | **`8`** | `0` |
| **`M2 × 4 × 3.5 mm` OD** | `3.5 mm` OD × `4.0 mm` L *(or `3.0 mm` L)* | `Ø3.2 mm` | `base_tray_driver` (`4`), `2 × adaptor_base` (`8`), `head_floor_tray_imu` (`4`), head MCU/shutter locks (`4–5`), opt. SBC/arm/cooling trays (`4–20`) | **`21`** / **`18`** | `+16` |

---

## 2. Captive Steel Hex Nuts (`DIN 934`), Nyloc Nuts (`DIN 985`), Washers & `2020`/`2040` T-Nuts

| Nut / Washer Type | Standard Spec | Where Used | Qty by Subsystem |
|---|---|---|---|
| **`DIN 934` M5 Steel Hex Nut** | `8.0 mm` AF × `4.0 mm` H | Hybrid base (`6`) + each hybrid plinth (`6` per tier, incl. bottom cover) + `plinth_mobility` top (`8`) | Core + Cover: `12` · Full 7-Tier Mobile: `44` |
| **`DIN 934` M3 Steel Hex Nut** | `5.5 mm` AF × `2.4 mm` H | Hybrid base + Pan Cartridge (`23`), each hybrid plinth (`14`, bottom cover `10`), **`head_rear` overhang-free floor/ceiling side walls (`6` std + `0–8` opt. ceiling fans)**, opt. `neck_yoke` left-arm wall (`0–8`) | Core + Cover: `39–47` · Full Mobile Stack: `103–119` |
| **`DIN 934` M2 Steel Hex Nut** | `4.0 mm` AF × `1.6 mm` H | `neck_yoke` `bearing_crown_cover` (`2`), SBC/Arm Pmod headers (`4`–`8`) | Core: `2` · Full Stack: `10` |
| **`DIN 985` M8 Nyloc Nut + `DIN 125` M8 Washer** | `13 mm` AF | Diff-Drive rocker pivots (`2`) & droop-stop guides (`2`) | Full Mobile: `4` |
| **`DIN 985` M6 Nyloc Nut + `DIN 125` M6 Washer** | `10 mm` AF | `plinth_mobility` base (`12`), `caster_mount_plate` casters (`16`), `diff_rocker_anchor` top+bottom (`16`), `hub_axle_clamp` (`8`), scissor `KP001`/`lift_nema23_bracket` (`8`) | Tabletop: `12` · Full Mobile: `60` |
| **`DIN 985` M5 Nyloc Nut + `DIN 125` M5 Washer** | `8 mm` AF | `chassis_long_rib` `2020` corner gussets (`16`), `battery_clamp` (`8`), `front_antitip_bumper_ski` (`4`), `NEMA 23` lift flange (`4`), `AM-ARM200` base mounts (`8`) | Full Mobile: `40` |
| **`DIN 985` M4 Nyloc Nut** | `7 mm` AF | Front `80 mm` cooling fan (`4`) | Mobile Base: `4` |
| **`DIN 985` M3 Nyloc Nut** | `5.5 mm` AF | Mobility lower-deck modular trays (`20`), Bay 4R-U rib-rack L-shelf (`5`), scissor `KW12` limit brackets (`4`), opt. ToF bracket (`2`) | Mobile + Lift: `31` |
| **`DIN 985` M2 Nyloc Nut** | `4.0 mm` AF | Scissor `KW12` roller-lever micro limit switches onto `2× lift_limit_switch_bracket` (`4`) | Scissor Lift: `4` |
| **Sliding `2020`/`2040` M5 T-Nuts (Hammer/Slide)** | European `20`-series `6 mm` slot, `M5` thread | Scissor lift `4 × 380 mm` `2020` guide-rail backbones (`40`), `2040` crossbeam nut crosshead (`4`), `4 × 180 mm` `2020` corner pillar bulkheads (`8`) | Full Mobile: **`52`** *(order `60`)* |

---

## 3. Master Screw Shopping List by Subsystem

### A. Hybrid Core Desktop (`base/` + `common/` + Chosen Head + `plinth_bottom_cover`)
- **`M5 × 20 mm` SHCS (`DIN 912`) + `DIN 125` M5 washers:** `6` (Core → Bottom Cover; add `+6` per optional hybrid plinth, `+8` into `plinth_mobility` top!)
- **`M3 × 12 mm` SHCS:** `12` (`6` Pan Cartridge → laminated top plates, `2` outboard `pan_servo_plate`, `4` `neck_yoke` → `pan_wheel_hub`)
- **`M3 × 10 mm` SHCS:** `38` (`14` hybrid core cheeks/panels, `10` bottom cover cheeks/panels, `1` top bridge tie, `4` `yoke_wire_cover`, `4` `tilt_hub_left`, `4` `tilt_wheel`, `1` spare; add `+14` per optional hybrid plinth!)
- **`M3 × 8 mm` SHCS / CSK:** `25` (`6` yoke covers, `4` head join, `2` speaker bar, `1` `pan_stop_dog`, `2` DC clamp, `4` rear door CSK, `4` card holder CSK, `2` `plinth_io_plate`)
- **`M3 × 6 mm` SHCS / Pan:** `50` (board trays, LCD/mic/sensor retainers, `head_floor_tray_imu`)
- **`M2 × 12 mm` SHCS (`DIN 912`):** `4` (`tilt_pinion` → `ST3215-HS` horn — exact `12 mm`, do NOT use `14 mm`!)
- **`M2 × 10 mm` SHCS (`DIN 912`):** `2` (`bearing_crown_cover` ×2 into `neck_yoke` captive `M2` hex nuts)
- **`M2 × 8 mm` SHCS (`DIN 912`):** `4` (`pan_servo` → `pan_servo_plate`)
- **`M2 × 6 mm` SHCS / CSK / Pan:** `29` (`4` `pan_pinion`, `4` `tilt_servo`, `8` CSK USB adaptors, `13` Pan PCBs/IMU/shutter)

### B. `AM-ARM200` Manipulator (Per Single Arm — Double for Dual-Arm!)
- **`M5 × 16 mm` SHCS + nyloc:** `4` (base plate `80 × 60 mm` mount onto `arm_wing_plate_mobile`)
- **`M3 × 10 / 12 mm` SHCS:** `24` (`STS3095` M1/M2/M3 clevis horns & body mounts + wrist linkages)
- **`M2.5` eliminated → `M2 × 8 / 10 mm` SHCS:** `28` (`STS3215` M4/M5/M6/M7 horns, body tabs & gripper jaw)

### C. BLDC Hub Diff-Drive 2-Deck Mobility Base + Zero-Bending NEMA 23 Scissor Lift + Elevated `2020` Arm Towers
- **`M8 × 70 mm` Hex/SHCS Pivot & Droop Bolts:** **`4`** (`2` rocker pivots + `2` spring droop-stop guides, + `4 × M8` nylocs & **`4 × DIN 125 M8` `1.6 mm` stainless shim washers** spacing pivot `608-2RS` inner races off anchor clevis cheeks!)
- **`M6 × 35 mm` SHCS (`DIN 912`):** **`8`** (`2 × 2` stacked `5.0 mm` metal `hub_axle_clamp.dxf` plates clamping `Ø16 mm` BLDC hub axles onto `diff_rocker_arm` L/R)
- **`M6 × 20 mm` SHCS (`DIN 912`):** **`28`** (`12` `plinth_mobility` base, `8` `diff_rocker_anchor` bottom ears, `4` scissor `KP001` blocks, `4` `lift_nema23_bracket` outboard sky-open ears)
- **`M6 × 20 mm` Flush CSK (`DIN 7991`):** **`8`** (`diff_rocker_anchor` top ears through `mobility_sensor_deck`)
- **`M6 × 16 mm` SHCS (`DIN 912`):** **`16`** (`4 × Ø75 mm` swivel casters → `caster_mount_plate.dxf`)
- **`M5 × 16 mm` Flush CSK (`DIN 7991`):** **`36`** (`32` top+bottom `45°` `2040` caster risers + `4` top `2020` corner pillars — `mobility_upper_deck` needs ZERO countersinking!)
- **`M5 × 16 mm` SHCS (`DIN 912`):** **`48`** (`4` bottom `2020` corner pillars + **`12` top & bottom `60 mm` `2020` sensor-gallery standoffs** + **`16` top & bottom `2020` arm pedestal tower columns** + `8` `battery_clamp` + `4` scissor `2040` crossbeam counterbored end-caps + **`4` `NEMA 23` lift motor flange**) *(zero-tap option: use COTS `M5 × 16` self-tapping extrusion screws or `M4` thru-bolts/rods through the untapped `Ø4.2 mm` `2020` cores!)*
- **`M5 × 20 mm` SHCS (`DIN 912`):** **`4`** (recessed `front_antitip_bumper_ski` ×2)
- **`M5 × 14 mm` SHCS (`DIN 912`):** **`4`** (`tr12x2_nut_crosshead` → `2040` bottom T-nuts)
- **`M5 × 12 mm` SHCS (`DIN 912`) + Flush CSK:** **`64`** (`40` scissor `2020` guide-rail backbones, `16` `chassis_long_rib` `2020` corner gussets [4 top CSK], `8` front/rear bulkheads → `2020` corner pillars)
- **`M4 × 35 mm` SHCS + `M4` Nylocs:** **`4`** (optional front `80 × 80 × 25 mm` `24 V` cooling fan)
- **`M4 × 10 mm` Socket Set Screws (`DIN 916`) + `2 × DIN 934 M4` Captive Steel Hex Nuts:** **`2`** (`lift_wheel_40t` `Ø30 × 9 mm` front hub onto filed flats of `TR12×2` leadscrew — OR substitute `1 × M4 × 35 mm` SHCS + nyloc through a cross-drilled `Ø4 mm` hole!)
- **`M3 × 6–8 mm` Socket Set Screw (`DIN 916`) + `1 × DIN 934 M3` Captive Steel Hex Nut:** **`1`** (`lift_pinion_16t` front collar onto `NEMA 23` `Ø8.0 mm` D-flat, compatible with `21–24 mm` shafts!)
- **`M3 × 16 mm` SHCS (`DIN 912`) + `M3` Nylocs:** **`4`** (`2 ×` Front & Rear `mob_cliff_tof_mount.3mf` → `5 mm` Al bulkheads at `X = ±30.5, Z = 196.0`)
- **`M3 × 12 mm` SHCS (`DIN 912`) + `M3` Nylocs:** **`31`** (`20` for 5 lower-deck `mob_tray_*` bays + `5` bolting Bay 4R-U `mob_tray_power_upper_protect_fuse` gusseted L-shelf directly to `5 mm` Al `chassis_long_rib_right` [zero standoffs!] + `4` for `2 × lift_limit_switch_bracket` + `2` for opt. `lift_tof_bracket`; add `+5` per extra `mob_tray_rib_shelf_universal` L-shelf!)
- **`M3 × 10 mm` SHCS (`DIN 912`) + `M3` Nylocs:** **`8`** (`2 × VL53L5CX` `8×8` cliff/obstacle ToF breakouts → `2 × mob_cliff_tof_mount.3mf`)
- **`M2 × 12 mm` SHCS (`DIN 912`) + `DIN 934 M2` Hex Nuts:** **`4`** (`2 × KW12` horizontal roller-lever limit switches on `lift_limit_switch_bracket.3mf`)
- **`M3 × 6 mm` Screws:** **`20+`** (securing `BNO085`, `Nucleo-G4`, `TJA1051`, `ZS-X11H`, `INA226`, `5 V/5 A` buck, `XH-M609`, `4-Way` fuse block, and `VL53L4CD` onto their swappable 3DP trays)
