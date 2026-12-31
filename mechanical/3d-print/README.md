# CotBot™ `v02.00` — 3D-Printable Parts (`mechanical/3d-print/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CERN-OHL-P-2.0 (Hardware / `.3mf`) · CC BY 4.0 (Docs)

Every `.3mf` file in this folder is **pre-oriented flat on `Z = 0`** and embeds printer-agnostic **`Metadata/model_settings.config`** per-object overrides (walls, infill, seam, and tuned PETG-HS `SLIM30-ULTRA` supports strictly where needed) with **zero `project_settings.config` printer lock-in**.

---

## Category Summary (`124` `.3mf` Files Total)

| Folder | `.3mf` Count | Support Budget | What It Contains |
|---|---:|---:|---|
| `hybrid/` | **`28`** | **`0.00 g`** | `5` base cheeks & 3-pc Pan Drive Cartridge + `8` modular side cheeks (`90/86/78/19 mm`) + `15` support-free universal-grid trays/bezels (incl. overhang-free heat-insert `sbc_speaker_enclosure.3mf` & `base_front_sensor_bar.3mf`) |
| `common/` | **`24`** | **`2.55 g`** *(head_rear only)* | `100%` support-free `250 mm` teardrop `neck_yoke`, shared `head_rear` (`14×` captive M3 nuts + `6×` rear inserts), `head_floor_tray_{imu,universal}`, pan/tilt involute gears & rodless `6808-2RS` hubs, `dc_jack_clamp`, `plinth_io_plate`, and `5× sbc_tray_*` |
| `head-ard-mod/` | **`7`** | **`0.00 g`** | Flagship `Arduino UNO Q` + Media Carrier `5"` `72 mm` Stereo Head: `ard_head_front`, `ard_sensor_bar`, `ard_lcd_clip`, `ard_camera_shutter`, `ard_uno_q_clamp_clip`, `ard_tray_uno_q_media`, `ard_tray_custom_universal` |
| [`am-arm200/`](am-arm200/README.md) | **`8`** | `88.65 g` / arm | Open-source [`AM-ARM200`](https://github.com/liyiteng/AM-ARM) (`liyiteng/AM-ARM`, Apache-2.0; `6+1` DOF, `522.5 mm` reach, `1 kg` payload) arm links (`~660 g` PETG-HS / arm) |
| `mobility-diff-base/` | **`34`** | `42.92 g` *(Option 1 forks)* | `plinth_mobility` (`0.00 g` sup), `arm_riser_collar` (`×4`, `0.00 g`), Option 1 Compliant Rocker BLDC hub pods, **Option 2 Swappable `NEMA 23` `3.125:1` geared pods** (`nema23_rocker_{anchor,arm}_{left,right}`, `wheel_gear_50t` [`0.00 g` sup], upgraded `omni_wheel_pod_bracket` [`0.00 g` sup!]), **`mob_cliff_tof_mount` (`×2`, Front & Rear `35°` downward `VL53L5CX` `8×8` cliff/pothole/low-obstacle visor mount, `11.8 g`, `0.00 g` sup, angle-agnostic `46 × 32.5 mm` bulkhead cutouts for `0°–45°` drop-in swaps!)**, **`lift_nema23_bracket` (`37.9 g`), `lift_pinion_16t` (`7.5 g`, reused on Option 2 wheels!), `lift_wheel_40t` (`31.4 g`), `lift_limit_switch_bracket` (`×2`, crush-proof Lower/Upper `KW12` mounts, `0.00 g` sup!)**, opt. **`lift_tof_bracket` (`12.8 g`) & `lift_tof_target` (`12.7 g`)** (`VL53L4CD` height ToF, `0.00 g` sup), **`12` modular `0.00 g`-support lower-deck & vertical rib-rack L-shelf trays (`mob_tray_*`)** *(deterministic Bay 1 `BNO085`/universal IMU + swappable `Nucleo-G4`/`UNO-R4`/universal MCU + `ZS-X11H`/`TB6600`/`FOC` drivers + lift `TB6600` + Bay 4R 2-tier rib-rack power corridor [`mob_tray_power_ina226` lower + gusseted `mob_tray_power_upper_protect_fuse` L-shelf bolted directly to 5 mm Al rib via `5× M3×12` — zero standoffs, `+69 mm` clear of 360° casters!] + reusable `mob_tray_rib_shelf_universal` L-shelf for height-adjustable custom boards!)*, `battery_clamp_*`, `front_antitip_bumper_ski` |
| `low-cost-mcu-core-3dp/` | **`23`** | **`0.00 g`** | Optional **Config 4 (`mcu_core`)** self-contained 100% 3D-printed monolithic `base_shell`, `base_top_plate`, `19 mm` `plinth_bottom_cover`, trays, USB adaptor case & `4.3"` `ESP32-P4-NANO` head (zero laser cutting; pair with `common/`!) |

---

## Primary Material & OrcaSlicer Presets

- **Recommended Material:** **PETG-HS** (`240–250 °C` nozzle, `75–80 °C` bed, `0.4 mm` nozzle) for all structural, gear, bearing-seat, and warm-regulator parts (`75–80 °C` HDT prevents creep under `M5` stack loads and `LTC3780`/servo heat).
- **One-Click OrcaSlicer Bundles:** Import [`orcaslicer-profiles/CotBot_OrcaSlicer_Profiles_A-F.zip`](orcaslicer-profiles/CotBot_OrcaSlicer_Profiles_A-F.zip) and [`orcaslicer-profiles/CotBot_PETG-HS_Support_Presets.zip`](orcaslicer-profiles/CotBot_PETG-HS_Support_Presets.zip) — see [`orcaslicer-profiles/README.md`](orcaslicer-profiles/README.md).
- **Full 124-Part Manifest:** See [`parts-list.md`](parts-list.md) and [`parts-list.csv`](parts-list.csv).
