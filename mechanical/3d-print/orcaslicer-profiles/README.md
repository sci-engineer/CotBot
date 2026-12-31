# CotBot — One-Click Universal OrcaSlicer Process Presets (Profiles A–F & PETG-HS Support Presets)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CC BY 4.0 / CERN-OHL-P-2.0 · Target slicer: [`OrcaSlicer`](https://github.com/SoftFever/OrcaSlicer)

These printer-agnostic **Process Presets** (`compatible_printers: []`, `0.4 mm` nozzle) work on **any FDM printer** in **OrcaSlicer** or **Bambu Studio** (Sovol SV06 Plus ACE, Bambu Lab A1/P1/X1, Prusa MK3/MK4, Voron, Creality, Elegoo, QIDI, etc.) **without modifying or overriding your printer or filament profile**.

> **Full PETG-HS Easy-Release Support Reference (`SLIM30+`, `SLIM30-ULTRA`, `T4` Snug & Filament Cooling):** See **[`petg-hs-support-parameters.md`](petg-hs-support-parameters.md)** for copy-pasteable parameter tables, Python reuse snippets, and troubleshooting for future parts that require supports.

---

## One-Click Import in OrcaSlicer

1. Open **OrcaSlicer** and select **your own Printer** (e.g., `Sovol SV06 Plus ACE 0.4 nozzle`) and **your own PETG Filament** profile.
2. Click **`File → Import → Import Configs...`** and select one of:
   - **`CotBot_OrcaSlicer_Profiles_A-F.zip`** *(complete one-click pack: all **6 Process Profiles `A`–`F`** + all **4 PETG-HS Support Process Presets** + **PETG-HS Filament Preset** — OrcaSlicer natively accepts `.zip` and `.json`!)*,
   - **`CotBot_PETG-HS_Support_Presets.zip`** *(lightweight portable pack containing only the **4 PETG-HS Support Process Presets** (`SLIM30+`, `SLIM30-ULTRA` `0.20`/`0.16 mm`, `T4` Snug) + **`CotBot_Filament_PETG-HS_0.4mm.json`** — ideal for reusing on any future parts!)*, **OR**
   - Individual **`CotBot_*.json`** files in this folder.
3. Open any CotBot `.3mf` file from `../hybrid/`, `../full-3d-print/`, `../common/`, `../mcu-mod/`, `../ard-mod/`, `../arms/`, or `../mobility-base/`:
   - Each `.3mf` already embeds printer-agnostic **per-object overrides** (`Metadata/model_settings.config` — walls, infill %, `Inner/Outer` vs `Outer/Inner`, Arachne, brim, elephant's foot comp, and tuned Phase 2 PETG-HS `SLIM30-ULTRA` / `T4` Snug support settings where needed).
   - Pick the matching **`CotBot Profile A–F`** from OrcaSlicer's **Process** dropdown (and **`CotBot PETG-HS (0.4mm)`** in **Filament** — `235 °C` steady / `245 °C` L1, `0.95` flow, `100%` interface & overhang fan!) to set the exact global **layer height (`0.20 mm` vs `0.16 mm`)** and overhang/bridge cooling, then click **Slice**!

> **Safe for other slicers & printers:** None of the `.3mf` files contain `project_settings.config`, printer G-code, or filament presets. PrusaSlicer, Cura, FreeCAD, and Blender simply ignore `Metadata/model_settings.config` and open the geometry cleanly.

---

## Preset Summary

| Preset File | Layer Height | Walls & Order | Infill | Brim | Used For |
|---|---:|---|---:|---|---|
| `CotBot_Profile_A_Flat_Covers_Trays_0.20mm.json` | `0.20 mm` | `3` (`Inner/Outer`) | `20%` gyroid | `no_brim` | 22 flat covers & swappable board trays |
| `CotBot_Profile_B_Base_Plinths_0.20mm.json` | `0.20 mm` | `4` (`Inner/Outer`) | `25%` gyroid | `5 mm` outer (`0.24 mm` gap) | 4 large `240 × 220 mm` base & plinth shells |
| `CotBot_Profile_C_Head_Shells_0.16mm.json` | **`0.16 mm`** | `4` (**`Inner/Outer`**) | `20%` gyroid | **`no_brim`** | 4 head bezels & rear shells (`45°`-start outer fillet) |
| `CotBot_Profile_D_Yoke_Hubs_0.20mm.json` | `0.20 mm` | `4` (`Inner/Outer`) | `30%` gyroid | `no_brim` | Structural yoke (**100% support-free** teardrop `neck_yoke`!), Pan Cartridge, hubs, `plinth_mobility`, arm links (`SLIM30-ULTRA` where supported) |
| `CotBot_Profile_E_Precision_Gears_0.16mm.json` | **`0.16 mm`** | `5` (**`Outer/Inner`**) | `45%` gyroid | **`no_brim`** | `4` straight involute spur gears (`50 mm/s` outer wall) |
| `CotBot_Profile_F_Shutters_Clips_0.16mm.json` | **`0.16 mm`** | `4` (**`Outer/Inner`**, Arachne) | **`100%`** | **`no_brim`** | Shutters, `bearing_crown_cover`, clips, clamps & USB adaptors |
| `CotBot_Filament_PETG-HS_0.4mm.json` | — | `235 °C` (`245 °C` L1) | `0.95` flow | `80/75 °C` bed | Companion PETG-HS filament preset (`16 mm³/s` MVS, **`100%` support-interface & overhang fan** for crisp release!) |

### Reusable Standalone PETG-HS Support Presets (Supports ON by Default — For Future Parts)

Select any of these directly in OrcaSlicer paired with **`CotBot PETG-HS (High-Speed PETG 0.4mm)`** whenever you print a new part that requires supports (full parameter guide in **[`petg-hs-support-parameters.md`](petg-hs-support-parameters.md)**):

| Preset File | Layer Height | Support Recipe | Best Used For |
|---|---:|---|---|
| [`CotBot_Support_PETG-HS_SLIM30plus_0.20mm.json`](CotBot_Support_PETG-HS_SLIM30plus_0.20mm.json) | `0.20 mm` | **`SLIM30+`** (`tree_slim`, `30°`, `0.31 Z`, `0.78 XY`, `2L @ 0.65`, `0.90` flow, `40 mm/s`, `1.0 mm` tip) | **Default reusable PETG-HS support profile** — balanced overhang accuracy & clean snap-off on future general parts |
| [`CotBot_Support_PETG-HS_SLIM30ultra_0.20mm.json`](CotBot_Support_PETG-HS_SLIM30ultra_0.20mm.json) | `0.20 mm` | **`SLIM30-ULTRA`** (`tree_slim`, `28°`, `0.33 Z`, `0.85 XY`, `3L @ 0.75`, `0.85` flow, `35 mm/s`, `0.8 mm` tip) | Ultra-easy release on thick/stiff pockets, arm links & rocker clevises |
| [`CotBot_Support_PETG-HS_SLIM30ultra_0.16mm.json`](CotBot_Support_PETG-HS_SLIM30ultra_0.16mm.json) | **`0.16 mm`** | **`SLIM30-ULTRA (0.16)`** (`tree_slim`, `30°`, `0.28/0.30 Z`, `0.80 XY`, `2L @ 0.75`, `0.85` flow, `35 mm/s`, `0.8 mm` tip, build-plate-only) | Fine shells (`head_rear`, jaws) & parts with captive hex-nut pockets |
| [`CotBot_Support_PETG-HS_T4_Snug_0.20mm.json`](CotBot_Support_PETG-HS_T4_Snug_0.20mm.json) | `0.20 mm` | **`T4` Snug** (`normal(auto)` `snug`, `30°`, `0.32 Z`, `0.80 XY`, `2L @ 0.75`, `0.90` flow, `40 mm/s`, `3 mm` rectilinear) | Flat horizontal ledges/cutouts (avoid on circular bores) |

*(See **[`3D-print/3mf-print-profiles.md`](../parts-list.md)** for every `.3mf` grouped by Profile `A`–`F` AND by robot section — Common, MCU Head, Arduino Head & Dual-Arm Extension — and [`docs/common/printing.md`](../README.md#5-complete-55-part-print-matrix-common--mcu-mod--ard-mod) for detailed orientation & calibration notes.)*
