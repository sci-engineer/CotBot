# CotBot™ `v02.00` — Flat-Pack Laser-Cut Plates (`mechanical/laser-cut/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CERN-OHL-P-2.0 (`.dxf` / `.svg`) · CC BY 4.0 (Docs)

**100% flat 2D laser-cut panels — zero sheet-metal bending, zero welding, zero CNC milling.** Every mobile & hybrid plate fits standard `500 × 500 mm` laser cutting beds (`≤ 480 × 480 mm`), except the single-piece `600 × 330 mm` Tabletop Calibration Plate.

---

## 1. Unified-Grid Hybrid Torso Panels (`hybrid-3mm/` — `14` `.dxf` + `7` `.svg`)

- **Material:** **`3.0 mm` Baltic Birch Plywood, Cast Acrylic (PMMA), or Delrin/POM** — **NEVER laser-cut ABS or PVC** (toxic chlorine/cyanide fumes!).
- **Universal Floor Simplification (`-42%` fewer DXFs vs. `v01.00`!):** ALL four active tiers (`base`, `sbc`, `batt`, `dcdc`) share **ONE identical `panels/common_panel_base_grid.dxf`** (`75 × M3` `20 × 20 mm` universal mounting grid)!
  - **Config 1 (`core`, 4-tier):** Cut `4× common_panel_base_grid.dxf` + `base_top_{lower,upper}` + `base/{front,back}` + `sbc/{front,back}` + `dcdc/{front,back}` + `batt/{front,back}` + `plinth_bottom_cover/{base,front,back}` = **`17` physical `3.0 mm` panels** (`14` unique DXFs).
  - **Configs 2 & 3 (`tabletop_am200` & `mobile_am200`, 5-tier torso on `plinth_mobility`):** Omit `plinth_bottom_cover` and cut `5× common_panel_base_grid.dxf` + `2× batt/{front,back}` = **`17` physical `3.0 mm` panels** (`11` unique DXFs).

---

## 2. Mobility Base, Scissor Lift, Unified `+210 mm` Towers & Tabletop (`mobility-scissor-tabletop-5mm/` — `18` `.dxf` + `3` `.svg`)

- **Material:** **`5.0 mm` 6061-T6 Aluminum** (recommended for stiffness and precision; `9–12 mm` Baltic Birch Plywood optional for light budget mobility builds).

| Subsystem | Physical Plates | Exact `.dxf` Files & Quantities |
|---|---:|---|
| **2-Deck Mobility Base *(Up to Sensor Plate, `Z = 230 mm`, `180 mm` Bay)*** | **`14`** | `mobility_lower_deck_diff.dxf` (`×1`, or `_omni.dxf` for 4WD), `mobility_sensor_deck.dxf` (`×1`, w/ `3` aligned scissor ToF & `KW12` limit-switch wire grommets), `chassis_long_rib.dxf` (`×2`, w/ `63`-hole `20 × 20 mm` M3 vertical rack-mount grid & `76 × 136 mm` wire portal), `chassis_front_bulkhead.dxf` (`×1`), `chassis_rear_bulkhead.dxf` (`×1`, w/ `34 × 24 mm` native battery charge-port grommet), `caster_mount_plate.dxf` (`×4`), **`hub_axle_clamp.dxf` (`×4`, stacked `2×` per side = `10 mm` metal BLDC axle clamp)** |
| **Motorized Double-X Scissor Lift *(incl. Lower Baseplate)*** | **`14`** | **`mobility_upper_deck.dxf` (`×1`, lower `480×480` scissor baseplate w/ `3` aligned ToF & `KW12` wire grommets!)**, `scissor_bar_320mm.dxf` (`×8`), `scissor_guide_plate_lower.dxf` (`×2`), `scissor_guide_plate_upper.dxf` (`×2`), `scissor_mount_plate.dxf` (`×1`, `480×390` top payload plate) |
| **Unified `+210 mm` Arm Wing Pedestal Towers *(Tabletop & Mobile)*** | **`9`** | `arm_wing_plate_mobile.dxf` (`×2`), `arm_riser_web_inner.dxf` (`×2`), `arm_riser_web_cross.dxf` (`×4`), `arm_portal_rear_tie_bar.dxf` (`×1`) |
| **Single-Plate Tabletop Calibration Baseplate *(Config 2 only)*** | **`1`** | `tabletop_am200_baseplate_600x330.dxf` (`×1`, `600 × 330 × 5.0 mm` — zero splice seams!) |

> **Combination Note (`Mobile Base + Scissor Lift`):** Mounting the Scissor Lift's lower baseplate (`mobility_upper_deck.dxf`) onto the 2-Deck Mobile Base's `mobility_sensor_deck.dxf` adds the **`6 × 60 mm` COTS `2020` mounting standoffs + `12 × M5 × 16` SHCS** (`mobility_lift_standoffs`), forming the `60 mm` Open Sensor Mezzanine.
