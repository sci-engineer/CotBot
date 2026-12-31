# CotBot™ `v02.00` — Open Modular DIY HRI, Manipulation & Mobile Robotics Platform

**CotBot™** by **`sci.engineer™`**  
**Author:** Mandeep Singh Bhatia (Founder, `sci.engineer™` / SciEngineer Robotics Corporation)  
**Release:** `v02.00` (Unified-Grid Hybrid Architecture + Bundled Offline Configurator)  
**License:** Permissive Open Source with Attribution — **CERN-OHL-P v2** (Hardware / CAD / 3MF / DXF) · **Apache-2.0** (Firmware / Host Libraries / ROS 2 / URDF / Configurator) · **CC BY 4.0** (Documentation & Media) — see [`LICENSE`](LICENSE), [`NOTICE`](NOTICE), and **[`DISCLAIMER.md`](DISCLAIMER.md)**.

![CotBot v02.00 Modular Open-Source HRI & Manipulation Platform Family](configurator/static/renders/cotbot_v02_family_hero.png)

> [!CAUTION]
> **IMPORTANT NOTICE — EXPERIMENTAL DIY OPEN-SOURCE PROJECT (NOT YET FULLY VERIFIED)**  
> **All designs, CAD/3MF/DXF files, BOMs, electrical schematics, firmware, host libraries, configurator outputs, and ROS 2 code in `CotBot™ v02.00` have NOT yet been fully physically built, bench-verified, corrected, or certified.** They are provided strictly **"AS IS" with NO guarantees, NO warranties, and NO safety certification of any kind**.  
> **You are solely responsible** for verifying every mechanical fit, electrical circuit, fuse, battery charger, E-Stop, and line of code before fabricating or powering on, and **you assume 100% of all risks**. Neither **Mandeep Singh Bhatia** nor **`sci.engineer™` (SciEngineer Robotics Corporation)** is legally responsible or liable for the safety of the design, errors, injuries, fire, property damage, or any other loss.  
> **Read [`DISCLAIMER.md`](DISCLAIMER.md) and complete its Pre-Build Verification Checklist before building.**

---

## Open & DIY Philosophy

**CotBot™ is 100% open, DIY-friendly, and free to build, modify, and use** — for personal makers, students, classrooms, academic HRI/AI laboratories, and commercial R&D alike — subject only to attribution and trademark notice under our permissive open-source licenses.

> **Open Core, Zero Lock-In:** `sci.engineer™` may offer separate optional commercial add-on modules and specialized robotics software (`WRAP™` / `EnWRAP™`) for teams that want turnkey extensions, **without ever restricting the free, open use, modification, or sharing of CotBot™**.

> **Upstream Open-Source Credit (`AM-ARM200`):** CotBot™'s `6+1` DOF manipulators (`mechanical/3d-print/am-arm200/` & dual-arm configurations) are based on the open-source **[`AM-ARM` (`AM-ARM200`) project by Li Yiteng (`liyiteng`)](https://github.com/liyiteng/AM-ARM)** (**Apache License 2.0**), adapted for CotBot™'s unified `+210 mm` towers, PETG-HS `.3mf` print profiles, wrist camera bracket, parallel `J1–J3` power trunk, and ROS 2 / MoveIt 2 integration — see [`NOTICE`](NOTICE) and [`mechanical/3d-print/am-arm200/README.md`](mechanical/3d-print/am-arm200/README.md).

> **Verification Status & Pre-Build Checklist (Yet to Be Fully Physically Verified):**  
> All parametric CAD assemblies (`0` OCCT interference overlaps), `124` PETG-HS `.3mf` print files (`101` flagship Unified-Grid Hybrid + `23` optional Low-Cost 100% 3DP Core-Only), `32` flat `.dxf` plates + `10` `.svg` sheets, the bundled offline HTML/JS **`configurator/`** app (`100%` Python ↔ C99 ↔ JS parity), firmware unit tests, and REP-103 ROS 2 + MoveIt 2 URDF/SRDF models have been checked in **CAD, slicer/DFM, and offline software tests ONLY**. **Full physical end-to-end hardware, electrical, thermal, and software verification, corrections, and updates are still in progress.** Before ordering parts or powering on, work through the full checklist in **[`DISCLAIMER.md`](DISCLAIMER.md)**:
> - [ ] Independently verify DXF dimensions/kerf, test-print small gear/fit coupons in dry PETG-HS, and confirm single-start `TR12×2` leadscrew (never `TR12×8`/ballscrew).
> - [ ] Multimeter-check polarity/shorts, pre-calibrate every `LTC3780` unloaded to `12.00 V`, confirm `5.00 V` on the `9–36 V → 5 V/5 A` mobile buck, use a `24 V 80 A JD2912` electromechanical DC E-Stop relay (never `SSR-40DA`), and use the `AM-ARM200` parallel `J1–J3` power trunk.
> - [ ] Label and isolate `14.6 V` (`4S`, `≤ 5 A` barrel) vs. `29.2 V` (`8S`, E-Stop + `30 A` breaker `OFF` via native BMS lead) charging; bench-test wheel drives lifted off the floor and `KW12` scissor limits unloaded before full assembly.

---

## Interactive Offline Configurator Included (`configurator/`)

Open **[`configurator/index.html`](configurator/index.html)** directly in any browser (**zero server, zero Python, zero internet required!**) to:
- Configure any of the **5 `CotBot™ v02.00` robot builds** or **24 standalone sub-assemblies** (`121` canonical parts)
- Preview live interactive SVG assembly blueprints alongside studio CAD renders
- Switch across **5 regional seed price profiles** (`USD`, `CAD`, `INR`, `EUR`, `GBP`) or upload your own custom `.csv`/`.json` `user-price-profile`
- Download your chosen configuration's **Markdown electrical schematic (`.md`)** directly, or export a single client-side **`.zip` BOM + Schematic bundle** (`bom_report.md`, `electronics_bom.csv`, `mechanical_bom.csv`, `schematic_<config>.md`, `schematic_00-index-and-i2c-map.md`, `config_summary.json`) directly in your browser

---

## What Is Included in `release/v02.00/`

```text
release/v02.00/
├── README.md                          # This release guide
├── LICENSE                            # Permissive open-source licenses (CERN-OHL-P v2 / Apache-2.0 / CC BY 4.0)
├── NOTICE                             # Attribution & CotBot™ / sci.engineer™ trademark notice
├── DISCLAIMER.md                      # Legal disclaimer, no-warranty/no-liability notice & pre-build verification checklist
├── .gitignore                         # Public GitHub ignore rules (Python/ROS 2 build caches & .env)
├── configurator/                      # Pure HTML/CSS/JS Interactive BOM Configurator (open index.html offline!)
│   ├── index.html                     #   Single-page offline app (zero server, client-side ZIP export)
│   ├── static/                        #   CSS, catalog_data.js, zip_writer.js, engine.js, app.js & studio renders
│   ├── seed_profiles/                 #   5 regional seed price profiles (USD/CAD/INR/EUR/GBP CSV & JSON)
│   └── user-price-profiles/           #   Editable 121-part full & 6-part partial CSV/JSON override templates
├── walkthroughs/                      # Complete start-to-finish build guides across all 5 configurations!
│   ├── README.md                      #   5-config selector matrix, build times & zero-waste upgrade path
│   ├── 01-core-hybrid-desktop.md      #   Config 1: Minimum 4-Tier Core Hybrid Desktop (Arduino UNO Q 5" Stereo)
│   ├── 02-tabletop-am200-unified-5tier.md # Config 2: Single-Plate 600x330 Tabletop AM-ARM200 (Unified 5-Tier!)
│   ├── 03-mobile-base-and-scissor-lift.md # Config 5: Standalone 2-Deck Mobile Base ± 60 mm Standoffs & Scissor Lift
│   ├── 04-mobile-diff-scissor-dual-am200.md # Config 3: Full Mobile Diff-Drive + Scissor Lift + Dual AM-ARM200
│   └── 05-low-cost-3dp-mcu-core.md    #   Config 4: Low-Cost Core-Only 100% 3DP ESP32-P4 Desktop (0 laser cutting)
├── mechanical/
│   ├── README.md                      # Mechanical architecture overview & fabrication matrix
│   ├── 3d-print/                      # 124 pre-oriented PETG-HS .3mf files (w/ embedded slicer settings)
│   │   ├── README.md                  #   PETG-HS material guide, Profiles A-F + SLIM30+ support presets
│   │   ├── parts-list.{csv,md}        #   Complete 124-part manifest & print profile table
│   │   ├── orcaslicer-profiles/       #   One-click OrcaSlicer .zip bundles + JSON presets
│   │   ├── hybrid/                    #   28 support-free (0.00 g) hybrid base, cheeks (90/86/78/19 mm) & 15 grid trays
│   │   ├── common/                    #   24 shared core parts (250 mm neck_yoke, head_rear, gears, 5x SBC trays)
│   │   ├── head-ard-mod/              #   7 flagship Arduino UNO Q + Media Carrier 72 mm Stereo Head .3mf files
│   │   ├── am-arm200/                 #   8 AM-ARM200 (6+1 DOF, 52 cm, 1 kg) arm link .3mf files + upstream README (liyiteng/AM-ARM)
│   │   ├── mobility-diff-base/        #   34 mobility BLDC hub & NEMA 23 pods, 12 swappable lower-deck & rib-rack L-shelf trays, Front/Rear 35-deg VL53L5CX cliff ToF mounts, lift gears/KW12 limits/ToF, plinth_mobility, collars, clamps & skis
│   │   └── low-cost-mcu-core-3dp/     #   23 self-contained 100% 3DP Core-only ESP32-P4 .3mf files (0 laser cutting)
│   ├── laser-cut/                     # 32 flat-pack .dxf plates + 10 .svg sheets (zero bending, zero welding!)
│   │   ├── README.md                  #   Material specs (3.0 mm Birch/Acrylic/POM; 5.0 mm 6061-T6 Al / 9-12 mm Ply)
│   │   ├── hybrid-3mm/                #   14 x 3.0 mm panels sharing ONE common_panel_base_grid.dxf (75x M3) + 7 SVGs
│   │   └── mobility-scissor-tabletop-5mm/ # 18 x 5.0 mm 2-deck base, scissor lift w/ baseplate, unified +210 towers & tabletop
│   ├── cots-parts/                    # Worldwide COTS extrusions (2020/2040), bearings, screws, nuts & inserts
│   ├── bom/                           # Complete multi-configuration Bills of Materials (CSV + Markdown, 121 parts)
│   ├── schematics/                    # 6 configuration-specific Markdown schematics (Mermaid power/signal graphs + pinouts)
│   └── assembly-guide/                # Step-by-step zero-deadlock mechanical & visual circuit assembly guides
└── software/
    ├── README.md                      # Software architecture, simulation & hardware quick start
    ├── firmware/                      # Arduino UNO Q (STM32U585 + Debian QRB2210), Mobility+Scissor MCU, protocol & SDK
    ├── host-libraries/                # Zero-dependency cross-platform Python host library, CLI, Web Console & GUI
    └── ros2/                          # ROS 2 (Jazzy/Humble) + Gazebo Sim + MoveIt 2 workspace, drivers & examples
```

---

## Supported `CotBot™ v02.00` Configurations (All 5 Builds)

<table>
  <tr>
    <td align="center" width="33%">
      <a href="walkthroughs/01-core-hybrid-desktop.md">
        <img src="configurator/static/renders/cotbot_hybrid_core_ard.png" alt="Config 1: Core Hybrid Desktop" width="100%" />
      </a><br />
      <strong>1. Core Hybrid Desktop (<code>core</code>)</strong><br />
      4-Tier Hybrid · UNO Q 5&quot; Stereo · <strong>$739.71</strong><br />
      <a href="walkthroughs/01-core-hybrid-desktop.md">Walkthrough</a> · <a href="mechanical/schematics/01-core-hybrid-desktop.md">Schematic</a>
    </td>
    <td align="center" width="33%">
      <a href="walkthroughs/02-tabletop-am200-unified-5tier.md">
        <img src="configurator/static/renders/cotbot_tabletop_am200.png" alt="Config 2: Tabletop Dual AM-ARM200" width="100%" />
      </a><br />
      <strong>2. Tabletop Dual <code>AM-ARM200</code> (<code>tabletop_am200</code>)</strong><br />
      Unified 5-Tier · +210 mm Towers · <strong>$1,503.36</strong><br />
      <a href="walkthroughs/02-tabletop-am200-unified-5tier.md">Walkthrough</a> · <a href="mechanical/schematics/02-tabletop-dual-am200.md">Schematic</a>
    </td>
    <td align="center" width="33%">
      <a href="walkthroughs/04-mobile-diff-scissor-dual-am200.md">
        <img src="configurator/static/renders/cotbot_mobile_am200_desk.png" alt="Config 3: Full Mobile 19-DOF" width="100%" />
      </a><br />
      <strong>3. Full Mobile 19-DOF (<code>mobile_am200</code>)</strong><br />
      Rocker Base + Scissor Lift + Dual Arms · <strong>$2,598.26</strong><br />
      <a href="walkthroughs/04-mobile-diff-scissor-dual-am200.md">Walkthrough</a> · <a href="mechanical/schematics/04-full-mobile-am200.md">Schematic</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="walkthroughs/03-mobile-base-and-scissor-lift.md">
        <img src="configurator/static/renders/cotbot_mobility_diff_base.png" alt="Config 5a: 2-Deck Mobile Diff-Drive Base" width="100%" />
      </a><br />
      <strong>5a. 2-Deck Mobile Base (<code>mobile_base</code>)</strong><br />
      BLDC Hubs · Front/Rear 35° Cliff ToF · <strong>$687.40</strong><br />
      <a href="walkthroughs/03-mobile-base-and-scissor-lift.md">Walkthrough</a> · <a href="mechanical/schematics/03-mobile-base-and-scissor-lift.md">Schematic</a>
    </td>
    <td align="center" width="33%">
      <a href="walkthroughs/03-mobile-base-and-scissor-lift.md">
        <img src="configurator/static/renders/cotbot_mobility_base_scissor_lift.png" alt="Config 5b: Mobile Base + TR12x2 Scissor Lift" width="100%" />
      </a><br />
      <strong>5b. Mobile Base + Scissor Lift</strong><br />
      60 mm Mezzanine · 355 mm TR12×2 Lift · <strong>$1,020.90</strong><br />
      <a href="walkthroughs/03-mobile-base-and-scissor-lift.md">Walkthrough</a> · <a href="mechanical/schematics/03-mobile-base-and-scissor-lift.md">Schematic</a>
    </td>
    <td align="center" width="33%">
      <a href="walkthroughs/05-low-cost-3dp-mcu-core.md">
        <img src="configurator/static/renders/cotbot_desktop_core.png" alt="Config 4: Low-Cost 100% 3DP MCU Core" width="100%" />
      </a><br />
      <strong>4. Low-Cost 100% 3DP MCU Core (<code>mcu_core</code>)</strong><br />
      ESP32-P4 · 4.3&quot; LCD · Zero Laser Cut · <strong>$427.38</strong><br />
      <a href="walkthroughs/05-low-cost-3dp-mcu-core.md">Walkthrough</a> · <a href="mechanical/schematics/05-low-cost-mcu-core-3dp.md">Schematic</a>
    </td>
  </tr>
</table>

| # | Config ID | Configuration | Footprint & Height | DIY COTS Est. (USD) | Primary Use Case |
|---:|---|---|---|---:|---|
| **1** | `core` | **Core Hybrid Desktop (4-Tier Stack)** — `ard-mod` UNO Q `5"` `72 mm` Stereo Head + Quiet Base (`ESP32-P4-Core` + `2×` Mics + Radar) + `90 mm` SBC Plinth *(default audio + DC-DC only; opt. full Edge-AI)* + `78 mm` Active-Cooled DCDC + `86 mm` Battery/Switch Plinth *(default tethered `12 V LRS-150-12` SMPS; opt. cordless `4S` pack)* | `240 × 220 mm` · `~558 mm` | **`$739.71`** *(`$696–$817`)* | Flagship desktop HRI companion with built-in conversational stereo audio & zero-waste upgrade base |
| **2** | `tabletop_am200` | **Single-Plate Tabletop `AM-ARM200` (Unified 5-Tier Torso)** — Monolithic `600 × 330 × 5 mm` Al calibration plate + `plinth_mobility` + **EXACT SAME 5-tier torso & `+210 mm` towers as Mobile** + Dual / Single / No `AM-ARM200` *(opt. `2× 4S` batteries, HRI audio & full SBC; default tethered `LRS-350-12` `12 V 29 A` SMPS)* | `600 × 330 mm` · `~692 mm` | **`$1,503.36`** *(`$1,524.86` w/ audio; `$943–$1,651`)* | Precision bimanual teleop, VLA & imitation learning — **100% zero-waste 1:1 upgrade to Mobile!** |
| **3** | `mobile_am200` | **Full Mobile Diff-Drive + Scissor Lift + `AM-ARM200`** — `480 × 480 mm` 2-Deck Rocker Base (`230 mm`, `180 mm` battery bay w/ `29 mm` top + `32.5 mm` rear wire room for Robu `25.6 V 24 Ah 8S4P` / `30 Ah` pack, Option 1 `2× ZS-X11H` / `JYQD` BLDC hubs or Option 2 `NEMA 23` geared pods; `Nucleo-G474RE/G431RB` + `TJA1051` CAN-FD + `INA226` + deterministic Bay 1 Base `BNO085` IMU + **Front/Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs** + wide-input `9–36 V → 5 V/5 A` buck, `24 V 80 A` `JD2912` DC E-Stop relay, rib-bolted `XH-M609` LVC & `4-Way` blade fuse power-split L-shelf) + `6× 60 mm 2020` Sensor-Mezzanine standoffs + `NEMA 23 + TR12×2` Scissor Lift w/ lower baseplate, horizontal `KW12` limits (`0–361 mm`) & `3` wire grommets (`355 mm` stroke) + fixed 5-tier torso (`2× 4S` LiFePO4 + Full SBC REQUIRED) + `+210 mm` Dual/Single `AM-ARM200` | `592 × 508 mm` · `1,197–1,552 mm` | **`$2,598.26`** *(`$2,038–$2,620`)* | Full-room `19-DOF` mobile manipulation from beds (`45 cm`) to high shelves (`174 cm` reach) |
| **4** | `mcu_core` | **Low-Cost Core-Only 100% 3DP `ESP32-P4` Desktop** — Zero laser cutting! 100% 3D-printed monolithic `base_shell` + `base_top_plate` + `19 mm` cover + shared `250 mm` yoke + `4.3"` `ESP32-P4-NANO` single-camera head + opt. `12 V 8 A` barrel brick | `240 × 220 mm` · `~314 mm` | **`$427.38`** *(`$411.38` no PSU)* | Budget makers, students & schools with ONLY a `250 × 250 mm` FDM 3D printer |
| **5** | `mobile_base` | **Mobile Base Only (2-Deck Diff-Drive ± Scissor Lift)** — Standalone `480 × 480 mm` 2-deck Compliant Rocker BLDC Hub AMR base (`180 mm` battery bay w/ `29 mm` top + `32.5 mm` rear wire room for Robu `25.6 V 24 Ah 8S4P` / `30 Ah` pack charged via pack native BMS charge port + `2× ZS-X11H`/`JYQD` + `Nucleo-G474RE/G431RB` `TJA1051` CAN-FD + `INA226` + deterministic Base `BNO085` IMU + **Front/Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs** + wide-input `9–36 V → 5 V/5 A` buck, `24 V 80 A` `JD2912` DC E-Stop relay, rib-bolted `XH-M609` LVC & `4-Way` blade fuse power-split L-shelf on swappable 3DP trays; swappable Option 2 `NEMA 23` geared pods) stopping at `mobility_sensor_deck` (`Z = 230 mm`, `14× 5 mm` Al plates, `20 × 20 mm` M3 grid) — optionally topped with `6× 60 mm` standoffs + `NEMA 23 + TR12×2` Scissor Lift w/ lower baseplate & horizontal `KW12` limits (`14× 5 mm` Al plates, `536–891 mm`) | `592 × 508 mm` · `230 mm` / `536–891 mm` | **`$687.40`** / **`$1,020.90`** | Standalone ROS 2 / Nav2 AMR mobility base or lifting mobile platform for custom payloads |

---

## Quick Start

1. **Configure & Export Your Custom BOM:** Double-click **[`configurator/index.html`](configurator/index.html)** — pick your configuration, region/currency (or upload custom supplier prices), and download a `.zip` BOM bundle.
2. **Follow Your Build Walkthrough:** Start at **[`walkthroughs/README.md`](walkthroughs/README.md)** for step-by-step tools, COTS shopping, 3D printing, laser cutting, wiring, and bring-up instructions.
3. **Regenerating From a Dev Git Clone:** Because generated binary `*.3mf` and `*.dxf` files are excluded from Git in `.gitignore`, run `python3 scripts/build_release_artifacts.py` (or `--stage-only` if `3D-print/` is already populated; add `--zip` to build `cotbot-v02.00-release.zip`).

---

## Safety, Charging & Legal Disclaimer

> **LiFePO4 Charging & Harness Safety (Read Before First Charge!):**
> - **Torso `4S` (`12.8 V` `18–24 Ah`) Plinths (`batt #1` / `batt #2`):** Orient the pack's `≤ 76 mm` axis vertically (`Z`) and exit `XT60`/charge leads out the **`+X` (right) side** (never over the top face!). Single front **`SW1`** (`KCD4-203` `BATT / OFF / WALL`) is a cold break-before-make selector — **shut down Linux before switching between `BATT` and `WALL`** (switching power-cycles the robot; center `OFF` cuts 100% power). Charge each pack independently (`SW1 = OFF`, or `SW1 = WALL` while running tethered!) via the `7.5 A`-fused rear `5.5 × 2.1 mm` barrel jack with a dedicated **`14.6 V` `4S` LiFePO4 CC/CV charger capped at `≤ 4–5 A`** (standard barrel jacks overheat above `5 A`!), and set `XH-M609` LVC to **`11.2 V` cutoff / `12.4 V` reconnect**.
> - **Mobile Base `8S` (`25.6 V` `24–30 Ah`) Pack:** Route the pack's factory native BMS charge lead uncut through the rear `34 × 24 mm` rubber grommet. Before charging, **1. press rear `Ø40 mm` E-Stop** and **2. flip the rear `30 A` DC breaker `OFF`**, then connect a dedicated **`29.2 V` `8S` LiFePO4 CC/CV charger (`≤ 5–8 A` matched to the native plug)**; set `XH-M609` LVC to **`21.6 V` / `23.6 V`**. **NEVER plug a `29.2 V` (`8S`) charger into a `14.6 V` (`4S`) torso plinth** — see the full harness & charging guide in [`mechanical/assembly-guide/wiring-and-electronics.md`](mechanical/assembly-guide/wiring-and-electronics.md).

**NO WARRANTY · NO GUARANTEE · SOLE USER RESPONSIBILITY · NO LIABILITY:** CotBot™ `v02.00` is an experimental, unverified DIY open-source hardware and software project provided strictly **"AS IS"** without warranty, guarantee, or safety certification of any kind. Builders and users are solely responsible for independent verification, electrical/mechanical safety, battery handling, regulatory compliance, and safe operation, and voluntarily assume all associated risk. To the maximum extent permitted by law, neither **Mandeep Singh Bhatia** nor **`sci.engineer™` (SciEngineer Robotics Corporation)** is legally responsible or liable for design safety, defects, injuries, fire, property damage, or any other loss arising from this project. See **[`DISCLAIMER.md`](DISCLAIMER.md)**, **[`LICENSE`](LICENSE)**, and **[`NOTICE`](NOTICE)** for full terms.
