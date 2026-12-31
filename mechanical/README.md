# CotBot™ `v02.00` — Mechanical Package (`mechanical/`)

Author: **Mandeep Singh Bhatia** (Founder, `sci.engineer™`)  
Hardware License: **CERN-OHL-P v2** (Permissive Open Hardware with Attribution)

---

## `v02.00` Unified-Grid Hybrid Architecture Principles

1. **Unified-Grid Hybrid Base & Plinths (`14` Unique `3.0 mm` DXFs, Zero Base/Plinth Brass Inserts, `0.00 g` Supports):**
   - All four active torso tiers (`base` `98 mm`, `sbc` `90 mm`, `batt` `86 mm`, `dcdc` `78 mm`) share **ONE universal `common_panel_base_grid.dxf`** (`75 × M3` `20 × 20 mm` mounting grid) clamped by **100% support-free (`0.00 g`) Left & Right PETG-HS side cheeks** (`DIN 934` captive steel `M5`/`M3` hex nuts — zero shell brass inserts!).
   - Consolidating arm power and active cooling into a single `78 mm` **`plinth_dcdc`** (`3 × 90° LTC3780` + `2 × 6015` PWM fans + `EMC2101`) saves **`-54 mm` torso height** vs. `v01.00`.
   - Overhang-free **`sbc_speaker_enclosure.3mf`** (`8 ×` straight-down M3 brass inserts + open `30 × 44.6 mm` central intake duct) and **`base_front_sensor_bar.3mf`** (`4 ×` M3 inserts) print at `0.00 g` supports with zero captive-nut overhang risk.
2. **Quiet Base Acoustic Zone + Simplified Flagship `ard-mod` `72 mm` Stereo Head:**
   - **Quiet Base (`98 mm`):** ZERO rockers, ZERO speakers, ZERO fans — `Waveshare ESP32-P4-Core-DEV-KIT` + `74AHCT126` drives all 3 servo buses while `2 × INMP441` stereo mics (`112 mm` baseline) + `HLK-LD2420` radar sit cleanly behind the solid front panel.
   - **Flagship Head (`ard-mod`):** `Arduino UNO Q` + **Media Carrier (`ASX00083`) ONLY** (Breakout Carrier eliminated), symmetric **`72 mm` stereo `IMX219`** (`X = ±36 mm`, twin N52 magnetic shutters), dead-centered `VL53L5CX` ToF (`X = 0`), floor `BNO085/BNO086` IMU (`123–140 mm` clear of dual quiet `4010/4020` `5 V` PWM ceiling fans), and direct shielded stereo line-out down the `Ø22.4 mm` hollow neck bore to SBC `TPA3110` (zero USB Audio DAC!).
3. **2-Deck Mobility Base + Scissor Lift (w/ Baseplate & `6 × 60 mm` Standoffs) + Unified 5-Tier Tabletop/Mobile:**
   - Standalone **2-Deck Mobility Base** stops cleanly at `mobility_sensor_deck` (`Z = 230 mm`, `180 mm` battery bay w/ `29.0 mm` top + `32.5 mm` rear wire clearance sized for Robu `25.6 V 24 Ah 8S4P` `152×145×~150 mm` & compatible `30 Ah` packs charged via pack native BMS connector; **`14 × 5.0 mm`** 6061-T6 Al plates incl. `4×` stacked metal `hub_axle_clamp.dxf` anti-rotation clamps & `63`-hole M3 vertical rib rack grids + **`12` swappable `0.00 g`-support lower-deck & vertical rib-rack L-shelf electronics trays** incl. deterministic Bay 1 Base `BNO085` IMU at `(0, -170, 52 mm)`, wide-input `9–36 V → 5 V/5 A` buck, `24 V 80 A` `JD2912` DC E-Stop relay, rib-bolted `XH-M609` LVC & `4-Way` blade fuse power-split L-shelf, plus `mob_tray_rib_shelf_universal`).
   - **Motorized Double-X Scissor Lift** owns its lower `480 × 480 mm` baseplate (`mobility_upper_deck.dxf`, **`14 × 5.0 mm`** Al plates total, with horizontal perpendicular-approach `KW12` lower/upper limit switches, optional `VL53L4CD` height ToF, and `3` aligned front-left wire grommets straight to Bay 2L MCU) and pairs with the base via **`6 × 60 mm` COTS `2020` mounting standoffs (`12 × M5 × 16` SHCS)** forming the `60 mm` Open Sensor Mezzanine.
   - **Tabletop & Mobile share the EXACT SAME 5-tier torso shells and `+210 mm` bolted `2020` arm pedestal towers** — 100% zero-waste Tabletop → Mobile upgrade!
4. **Optional Low-Cost Core-Only 100% 3DP Option (`low-cost-mcu-core-3dp/`):**
   - `23` self-contained `.3mf` files (`base_shell` + `base_top_plate` + `19 mm` cover + `4.3"` `ESP32-P4-NANO` head) paired with `common/` — **zero laser cutting required**.

---

## Subfolders

| Folder | Contents |
|---|---|
| **[`3d-print/`](3d-print/README.md)** | **`124` pre-oriented `.3mf` files** (`101` flagship Unified-Grid Hybrid + `23` optional 100% 3DP Core-Only `mcu_core`) with embedded printer-agnostic OrcaSlicer `Metadata/model_settings.config`, Profiles A–F + PETG-HS Support Presets (`orcaslicer-profiles/`), and [`parts-list.csv`](3d-print/parts-list.csv) / [`parts-list.md`](3d-print/parts-list.md). |
| **[`laser-cut/`](laser-cut/README.md)** | **`32` flat-pack `.dxf` plates + `10` `.svg` preview sheets**: `14 × 3.0 mm` Unified-Grid Hybrid panels (`hybrid-3mm/`, sharing ONE `common_panel_base_grid.dxf`) and `18 × 5.0 mm` 2-Deck Mobility Base, Scissor Lift (incl. `mobility_upper_deck.dxf`), Unified `+210 mm` Arm Towers & `600 × 330 mm` Tabletop Calibration Plate (`mobility-scissor-tabletop-5mm/`). |
| **[`cots-parts/`](cots-parts/README.md)** | Worldwide COTS cut lists (`2020`/`2040`), bearings (`6808-2RS`, `608-2RS`, `6000-2RS`, `51101`), `TR12×2`, ISO springs, servos, motors, `12 V` SMPS options, screws, captive `DIN 934` nuts, and `M3`/`M2` brass heat-set inserts. |
| **[`bom/`](bom/README.md)** | Complete `v02.00` Bills of Materials (`121` parts across `24` modules & `5` configs in CSV + Markdown, 100% synced with `configurator/index.html` and `robot-configure/`). |
| **[`schematics/`](schematics/README.md)** | **6 configuration-specific Markdown schematics** (Mermaid power/signal graphs, pinout tables, I2C address map, fuse/wire-gauge specs, and pre-power bring-up checklists for every `v02.00` configuration — replaces legacy KiCad!). |
| **[`assembly-guide/`](assembly-guide/README.md)** | Step-by-step mechanical assembly order, 3-domain power/quiet-base wiring guide, and workbench reference diagrams (`images/`). |
