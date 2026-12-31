# CotBot™ `v02.00` — Start-to-Finish Configuration Build Walkthroughs

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder)

Pick the exact **CotBot™ `v02.00`** configuration you are building below. Use the bundled offline **[`../configurator/index.html`](../configurator/index.html)** app at any time to toggle optional modules (cordless `4S` LiFePO4 batteries, `12 V` SMPS power supplies, `AM-ARM200` arm count, HRI stereo audio, or Scissor Lift), view regional pricing (`USD`/`CAD`/`INR`/`EUR`/`GBP`), and export a custom `.zip` BOM.

---

## Choose Your Configuration Walkthrough (`5` Full Configurations)

| # | Walkthrough | Config ID | Build Summary | Est. Time | Skill | DIY COTS Cost (USD)* |
|---:|---|---|---|---|---|---:|
| **1** | **[`01-core-hybrid-desktop.md`](01-core-hybrid-desktop.md)** | `core` | **Core Hybrid Desktop (4-Tier Stack)** — Arduino UNO Q `5"` `72 mm` Stereo Head + Quiet Base (`ESP32-P4-Core` + Mics + Radar) + `90 mm` SBC Plinth *(default speakers+amp+DC-DC only)* + `78 mm` Active-Cooled DCDC + `86 mm` Battery/Switch Plinth *(default tethered `LRS-150-12` `12 V` SMPS)* | `1 weekend` *(~12–16 h)* | Beginner–Intermediate | **`$739.71`** *(`$696–$817`)* |
| **2** | **[`02-tabletop-am200-unified-5tier.md`](02-tabletop-am200-unified-5tier.md)** | `tabletop_am200` | **Single-Plate `600 × 330 mm` Tabletop `AM-ARM200`** — **EXACT SAME 5-tier torso & `+210 mm` towers as Mobile!** Dual / Single / No `AM-ARM200`; batteries & full SBC optional *(default tethered `Mean Well LRS-350-12` `12 V 29 A` SMPS)* | `2 weekends` *(~20–26 h)* | Intermediate | **`$1,503.36`** *(`$943–$1,651`)* |
| **3** | **[`03-mobile-base-and-scissor-lift.md`](03-mobile-base-and-scissor-lift.md)** | `mobile_base` | **Standalone Mobile Base ± Scissor Lift** — `480 × 480 mm` 2-Deck Compliant Rocker BLDC Hub Diff-Drive AMR base (`180 mm` bay w/ `29 mm` top + `32.5 mm` rear wire room for Robu `25.6 V 24 Ah 8S4P` / `30 Ah` pack + `2× ZS-X11H`/`JYQD` + `Nucleo-G474RE/G431RB` `TJA1051` CAN-FD + `INA226` + deterministic Base `BNO085` IMU + **Front/Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs** + wide-input `9–36 V → 5 V/5 A` buck, `XH-M609` LVC, `24 V 80 A` `JD2912` DC E-Stop relay & `4-Way` blade fuse power-split harness on swappable 3DP trays; swappable Option 2 `NEMA 23` geared pods) up to `230 mm` sensor plate (`14× 5 mm` Al plates); optionally add `6× 60 mm` `2020` standoffs + `NEMA 23 + TR12×2` Scissor Lift incl. lower baseplate (`14× 5 mm` Al plates, `536–891 mm`) | `1–2 weekends` *(~14–22 h)* | Intermediate | **`$687.40`** / **`$1,020.90`** |
| **4** | **[`04-mobile-diff-scissor-dual-am200.md`](04-mobile-diff-scissor-dual-am200.md)** | `mobile_am200` | **Full Mobile Diff-Drive + Scissor Lift + Dual `AM-ARM200`** — Combines Walkthrough `02` + `03` with mandatory `2× 4S` LiFePO4 batteries & mandatory full `90 mm` SBC plinth (`19-DOF`, `1,197–1,552 mm` height) | `3–4 weekends` *(~35–45 h)* | Intermediate–Advanced | **`$2,598.26`** *(`$2,038–$2,620`)* |
| **5** | **[`05-low-cost-3dp-mcu-core.md`](05-low-cost-3dp-mcu-core.md)** | `mcu_core` | **Low-Cost Core-Only 100% 3DP `ESP32-P4` Desktop** — Zero laser cutting! Monolithic 3D-printed base + top plate + `19 mm` cover + shared `250 mm` yoke + `4.3"` `ESP32-P4-NANO` head + optional `12 V 8 A` barrel brick | `1 weekend` *(~10–14 h)* | Beginner | **`$427.38`** *(`$411.38` no PSU)* |

*\*Exact USD reference totals from `robot-configure/` & `configurator/index.html`, excluding shipping/taxes, optional user SBC, and user-chosen sensors on the Mobility Base.*

---

## 100% Zero-Waste Upgrade Ladder (`v02.00`)

- **Core Hybrid (`01`) → Tabletop `AM-ARM200` (`02`):** Unbolt `plinth_bottom_cover`, bolt the stack onto `plinth_mobility` + `batt #2` on the `600 × 330 mm` calibration plate, and add the `+210 mm` towers & arms — zero reprinted torso shells!
- **Tabletop `AM-ARM200` (`02`) → Full Mobile (`04`):** Unbolt `plinth_mobility` and the **EXACT SAME `+210 mm` bolted `2020` arm towers** from the `600 × 330 mm` plate and bolt them 1:1 onto `scissor_mount_plate` (just install the `2× 4S` battery packs & SBC fan/Pmods) — **ZERO swapped tower extrusions or shear webs!**
- **Mobile Base Only (`03`) → Mobile Base + Scissor Lift (`03`) → Full Mobile (`04`):** Bolt `6 × 60 mm` `2020` standoffs onto the pre-drilled `mobility_sensor_deck` to mount the Scissor Lift's lower baseplate (`mobility_upper_deck.dxf`), then bolt the 5-tier CotBot torso + towers on top!
