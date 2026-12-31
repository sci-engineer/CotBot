# CotBot™ `v02.00` Web Configurator (`cotbot-configure/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** Apache-2.0 (App) · CC BY 4.0 (Docs) · `AM-ARM200` attribution: [`liyiteng/AM-ARM`](https://github.com/liyiteng/AM-ARM) (`Apache-2.0`)

**100% pure static HTML, CSS, and vanilla JavaScript** web application (zero backend server, zero Python virtual environment, zero external CDN dependencies) for configuring **CotBot™ `v02.00`** robot builds and standalone sub-assemblies (Unified-Grid Hybrid Architecture, aligned 1:1 with [`mechanical/schematics/README.md`](../mechanical/schematics/README.md) & [`mechanical/README.md`](../mechanical/README.md)).

Visualizes your selected robot in real time (live interactive SVG technical blueprint + studio CAD render), enforces the exact same configuration rules as [`mechanical/bom/`](../mechanical/bom/README.md), displays PETG-HS print budgets / laser-cut plate counts / ROS 2 URDFs, applies **5 regional seed price profiles** or **custom uploaded `user-price-profile` files** in-browser, provides one-click **Markdown Electrical Schematic downloads (`.md`)** for your chosen configuration, and generates a single client-side **`.zip` BOM + Schematic bundle** containing:

- `bom_report.md` — Markdown BOM report with `v02.00` print/laser specs, policy notes & Electronic / Mechanical / Grand Total summary
- `electronics_bom.csv` — Separated Electronics BOM CSV
- `mechanical_bom.csv` — Separated Mechanical, 3D-Printing & Laser-Cut BOM CSV
- `schematic_<config>.md` & `schematic_00-index-and-i2c-map.md` — Configuration-specific Mermaid electrical schematic, pinouts, charging harness guide & master I2C/fuse index
- `config_summary.json` — Machine-readable build & pricing snapshot

---

## Quick Start (Zero Server Required)

**Option 1 — Open directly in any browser (offline `file://`):**
Double-click [`index.html`](index.html) or run:

```bash
xdg-open cotbot-configure/index.html   # Linux (or `open` on macOS / `start` on Windows)
```

**Option 2 — Serve with any static web server (or deploy directly to GitHub Pages / Netlify):**

```bash
python3 -m http.server 8000 --directory cotbot-configure
```

Then open **http://127.0.0.1:8000** in your browser.

---

## Architecture (Pure Static Frontend)

| File | Purpose |
|---|---|
| `index.html` | Single-page static HTML entry point (works over `file://` and HTTP) |
| `static/css/style.css` | Responsive dark-mode studio stylesheet |
| `static/js/catalog_data.js` | Auto-generated catalog + 5 regional seed profiles + embedded Markdown schematics + render inventory (`window.COTBOT_DATA`) |
| `static/js/zip_writer.js` | Zero-dependency PKZIP 2.0 + IEEE CRC-32 archive writer (`window.CotBotZip`) |
| `static/js/engine.js` | 1:1 pure-JS port of `cotbot_configure`, regional/custom pricing parser, visual metadata & exporters (`window.CotBotEngine`) |
| `static/js/app.js` | UI controller & live interactive SVG blueprint engine |
| `static/renders/` | Studio CAD preview renders referenced via relative paths |
| `seed_profiles/` & `user-price-profiles/` | Regional CSV/JSON seed profiles & editable user override templates |

---

## Supported `CotBot™ v02.00` Configurations & Standalone Modules

All configuration rules mirror `robot-configure/python/cotbot_configure` (`121` parts across `24` modules and `5` configurations):

- **Full `v02.00` Robot Configurations:**
  1. `core` — **1. Core Hybrid Desktop (4-Tier Stack: Head + Base + SBC + DCDC + Battery, No Arms):** `19 mm` holeless desk cover + `86 mm` Battery/Switch plinth (default **tethered mode**: ONLY single `KCD4-203` rocker `SW1` [`BATT / OFF / WALL`] + `25 A` fuse/diode + rear `XT60E-M` powered by optional **`Mean Well LRS-150-12` `12 V 12.5 A 150 W` SMPS** `+$22`; toggle cordless `4S LiFePO4 + LVC/MOSFET + INA226` `+$82.50`) + `78 mm` Active-Cooled 3-Rail DCDC plinth + **`90 mm` SBC plinth ALWAYS included** (default **minimal mode**: twin `52 mm` stereo speakers + `TPA3110` amp + Buck-Boost DC-DC; toggle full Edge-AI rear `4010` fan + dual Pmods `+$17.00`) + `98 mm` Quiet Base + `250 mm` yoke + `ard_head` (`~558 mm` · **`$739.71 USD`** default w/ SMPS & audio · `$717.71` without SMPS · `$795.71–$817.21` full cordless)
  2. `tabletop_am200` — **2. Single-Plate `600 × 330 mm` Tabletop `AM-ARM200` (Unified 5-Tier Torso — Opt. Batteries & SBC!):** Monolithic `600 × 330 × 5 mm` 6061-T6 calibration plate + `plinth_mobility` + the **EXACT SAME 5-tier hybrid torso shells** and **`+210 mm` bolted `2020` arm pedestal towers** as Mobile (zero-waste 1:1 upgrade!) + **Dual / Single / No `AM-ARM200`**. On Tabletop, BOTH the `2× 4S` batteries and full SBC cooling/Pmods are **OPTIONAL** — power tethered from an optional **`Mean Well LRS-350-12` `12 V 29 A (350 W)` SMPS** (`+$34`, dual `12 AWG XT60` leads into `batt #1`/`batt #2` rear `XT60E-M`) or add `2×` cordless packs & full SBC anytime (`~692 mm` · **`$1,503.36 USD`** Dual w/ `LRS-350-12` SMPS · `$1,651.36` full cordless)
  3. `mobile_am200` — **3. Full Mobile Diff-Drive + Scissor Lift + `AM-ARM200`:** `480 × 480 mm` 2-deck Compliant Rocker BLDC Hub Diff-Drive Base (`Z = 230 mm`, `180 mm` battery bay, `14× 5 mm` Al plates, vertical rib M3 rack grid + rigid L-shelves, `24 V 80 A JD2912` DC E-Stop relay + **Front/Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs**; upper mezzanine LiDAR excluded) + `6 × 60 mm` `2020` Sensor-Mezzanine standoffs + motorized `NEMA 23` + `TR12×2` Scissor Lift incl. lower baseplate & horizontal `KW12` limits (`355 mm` stroke) + `plinth_mobility` + `+210 mm` bolted `2020` arm towers + fixed 5-tier `482 mm` torso (`-54 mm` lower CG vs. `v01.00`: **MANDATORY `2×` isolated `4S` Battery plinths + Active-Cooled DCDC + MANDATORY `90 mm` Full SBC plinth** + Quiet Base) + **Dual / Single / No `AM-ARM200`** (`1,197–1,552 mm` · `19-DOF` · **`$2,598.26 USD`** Dual, excl. SBC & upper LiDAR)
  4. `mcu_core` — **4. Low-Cost Core-Only 100% 3D-Printed `ESP32-P4` Desktop ([Walkthrough 05 — Low-Cost 3DP MCU Core](../walkthroughs/05-low-cost-3dp-mcu-core.md)):** Zero laser cutting! Monolithic 3D-printed `base_shell` + `base_top_plate` + `19 mm` holeless `plinth_bottom_cover` + shared `250 mm` yoke + `ESP32-P4-NANO` `4.3"` single-camera head + optional **`12 V 8 A (96 W)` `5.5 × 2.1 mm` barrel DC power adapter** (`+$16`) (`~314 mm` · **`$427.38 USD`** w/ `12 V` brick · `$411.38` without PSU)
  5. `mobile_base` — **5. Mobile Base Only (2-Deck Diff-Drive ± Scissor Lift + 60 mm Standoffs):** Standalone `480 × 480 mm` 2-deck Compliant Rocker BLDC Hub Diff-Drive AMR base stopping cleanly at the open sensor plate (`Z = 230 mm`, `180 mm` lower battery bay, `14× 5 mm` Al plates, `20 × 20 mm` M3 deck & rib vertical rack grid w/ rigid L-shelves, `25.6 V 24–30 Ah 8S` LiFePO4 + `2× ZS-X11H/JYQD` BLDC drivers + `STM32 Nucleo-G4` / `UNO R4` + Bay 1 `BNO085` IMU + **Front/Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs** + `24 V 80 A JD2912` DC E-Stop relay + `XH-M609` LVC + `4-Way` blade fuse block + T-rear E-Stop/breaker/native charge grommet, `4× 608-2RS` rocker pods, `544 mm` track; upper LiDAR excluded) — toggleable with the zero-bending `NEMA 23 + TR12×2` Motorized Double-X Scissor Lift (which includes its lower `480 × 480 mm` mounting baseplate `mobility_upper_deck.dxf`, horizontal `KW12` limits & `3` aligned MCU wire grommets) PLUS the `6 × 60 mm` `2020` mounting standoffs forming the `60 mm` Open Sensor Mezzanine (`230 mm` Base Only **`$687.40 USD`** · `536–891 mm` w/ Standoffs & Scissor Lift **`$1,020.90 USD`**)
- **Standalone Sub-Assemblies (`24` Modules):**
  - **Heads:** `head_ard`, `head_mcu`
  - **Bases & Adapters:** `base_core`, `base_core_3dp_mcu`, `plinth_bottom_cover`, `plinth_mobility`
  - **Unified-Grid Hybrid Plinths:** `plinth_dcdc`, `plinth_bat_tethered`, `plinth_bat_pack`, `plinth_bat`, `plinth_sbc_min`, `plinth_sbc_io_fan`, `plinth_sbc`, `plinth_sbc_audio`
  - **External `12 V` Power Supplies:** `psu_12v_smps_350w`, `psu_12v_smps_150w`, `psu_12v_mcu_8a`
  - **`AM-ARM200` Manipulators:** `arm_am200_single`, `arm_am200_dual`
  - **Tabletop & Mobile Platforms:** `tabletop_am200_rig`, `mobility_diff_base`, `mobility_lift_standoffs`, `scissor_lift`, `arm_towers_mobile`

---

## Regenerating Seed Profiles & Static JS Data Bundle

After modifying `robot-configure/data/{configs.json,parts.csv}` or adding preview PNGs under `static/renders/`, regenerate all seed profiles, user templates, and `static/js/catalog_data.js` using Python stdlib only (zero pip installs):

```bash
python3 cotbot-configure/scripts/generate_seed_profiles.py
```

---

## Running Automated Verification Tests

Verifies 100% cent-for-cent parity between the pure-JS static configurator and `robot-configure/python/cotbot_configure` across all 74 config combinations, all 24 standalone modules, custom CSV/JSON uploads, client-side `.zip` integrity (incl. bundled Markdown schematics), render assets, and live browser DOM rendering (stdlib Python 3 + headless Chrome or Firefox):

```bash
python3 cotbot-configure/tests/test_static_app.py
```
