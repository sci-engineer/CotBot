# CotBot — PETG-HS Easy-Release Support Parameters Reference (`SLIM30+`, `SLIM30-ULTRA` & `T4` Snug)

> **Reusable across future CotBot parts & any `0.4 mm` FDM PETG-HS print!**
> All parameters below were empirically tuned and physically validated on **High-Speed PETG (`PETG-HS`)** through CotBot Phase 1–2 calibration tests (`01`–`06`) and verified with **OrcaSlicer `2.5.4 --strict`** (`0` warnings).

---

## 1. Quick-Start: One-Click Reuse in OrcaSlicer / Bambu Studio

1. Open **OrcaSlicer** and select **your own Printer** (`0.4 mm` nozzle — all presets set `compatible_printers: []` so your printer profile is never modified).
2. Click **`File → Import → Import Configs...`** and select either:
   - **[`CotBot_PETG-HS_Support_Presets.zip`](CotBot_PETG-HS_Support_Presets.zip)** *(portable 5-file pack: all **4 PETG-HS Support Process Presets** + **`CotBot PETG-HS (High-Speed PETG 0.4mm)`** filament preset — ideal for reuse in any future project)*, **OR**
   - **[`CotBot_OrcaSlicer_Profiles_A-F.zip`](CotBot_OrcaSlicer_Profiles_A-F.zip)** *(complete CotBot pack: Profiles `A`–`F` + all `4` Support Presets + PETG-HS Filament Preset)*, **OR**
   - Any individual `.json` preset file listed in Section 2.
3. For any future PETG-HS part requiring supports:
   - **Filament:** select **`CotBot PETG-HS (High-Speed PETG 0.4mm)`** *(critical — sets `100%` support-interface & overhang cooling fan + `235 °C` steady nozzle + `0.95` flow!)*.
   - **Process:** select **`CotBot Support PETG-HS SLIM30+ (0.20mm)`** *(or pick from the table below)*.
   - **Check `On build plate only`:** kept **ON (`1`)** by default to protect internal captive hex-nut pockets, wire channels, and bearing seats. Only uncheck (`0`) if an internal cavity truly has an unsupported floating overhang that cannot be reached from the build plate.
   - *(Note on existing CotBot `.3mf` files: CotBot `.3mf` files embed per-object overrides in `Metadata/model_settings.config`, which take precedence over the global process preset in OrcaSlicer. On fresh `.stl`/`.step`/custom parts — or after resetting object overrides in the `Objects` tab — the selected Support Process Preset applies directly.)*

---

## 2. Which PETG-HS Support Profile Should I Pick?

| Profile Name | Layer Height | OrcaSlicer Preset File | Python Dict (`3D-print/export_all_3mf.py`) | Best Used For |
|---|---:|---|---|---|
| **`SLIM30+`** *(Balanced Default)* | `0.20 mm` | [`CotBot_Support_PETG-HS_SLIM30plus_0.20mm.json`](CotBot_Support_PETG-HS_SLIM30plus_0.20mm.json) | `PETG_TREE_SUPPORT_SLIM30_PLUS` *(or `..._EVERYWHERE`)* | **General future PETG-HS parts needing supports** — balanced overhang accuracy + crisp detachment (`tree_slim`, `30°`, `0.31 Z`, `0.78 XY`, `2L @ 0.65`, `0.90` flow, `40 mm/s`, `1.0 mm` tip). |
| **`SLIM30-ULTRA`** *(Ultra-Easy Release)* | `0.20 mm` | [`CotBot_Support_PETG-HS_SLIM30ultra_0.20mm.json`](CotBot_Support_PETG-HS_SLIM30ultra_0.20mm.json) | `PETG_TREE_SUPPORT_SLIM30_ULTRA` *(`PETG_TREE_SUPPORT_ON`)* | **Thick/stiff structural pockets, arm links & rocker clevises** where effortless snap-off matters most (`tree_slim`, `28°`, `0.33 Z`, `0.85 XY`, `3L @ 0.75`, `0.85` flow, `35 mm/s`, `0.8 mm` tip). |
| **`SLIM30-ULTRA (0.16 mm)`** *(Fine Detail)* | **`0.16 mm`** | [`CotBot_Support_PETG-HS_SLIM30ultra_0.16mm.json`](CotBot_Support_PETG-HS_SLIM30ultra_0.16mm.json) | `PETG_TREE_SUPPORT_016_BUILD_PLATE` *(or `..._EVERYWHERE`)* | **Fine-layer (`0.16 mm`) shells & jaws** (`common/head_rear.3mf`, `moving_jaw`) — scaled Z/XY (`0.28/0.30 Z`, `0.80 XY`, `2L @ 0.75`, `0.85` flow, `35 mm/s`, `0.8 mm` tip, `build_plate_only = 1` keeps captive hex-nut pockets `100%` clean!). |
| **`T4` Snug** *(Flat Overhangs)* | `0.20 mm` | [`CotBot_Support_PETG-HS_T4_Snug_0.20mm.json`](CotBot_Support_PETG-HS_T4_Snug_0.20mm.json) | `PETG_SNUG_SUPPORT_BUILD_PLATE` *(or `..._INTERNAL`)* | **Flat horizontal bridges/ledges & rectangular cutouts** (`normal(auto)` `snug`, `30°`, `0.32 Z`, `0.80 XY`, `2L @ 0.75`, `0.90` flow, `40 mm/s`, `3 mm` rectilinear base). **Avoid on circular bores** (normal supports scar the lower arc). |

---

## 3. Complete Support Process Parameters (Manual Entry / Reference)

### 3.1 Support Tab Settings

| OrcaSlicer UI Setting | JSON Key | **`SLIM30+` (`0.20 mm`)** | **`SLIM30-ULTRA` (`0.20 mm`)** | **`SLIM30-ULTRA` (`0.16 mm`)** | **`T4` Snug (`0.20 mm`)** | Why It Matters for PETG-HS |
|---|---|---:|---:|---:|---:|---|
| Enable support | `enable_support` | `1` (ON) | `1` (ON) | `1` (ON) | `1` (ON) | Activates tuned supports out of the box |
| Type | `support_type` | `tree(auto)` | `tree(auto)` | `tree(auto)` | `normal(auto)` | Tree reaches around geometry; normal for flat ledges |
| Style | `support_style` | `tree_slim` | `tree_slim` | `tree_slim` | `snug` | `tree_slim` peels cleanly with minimal bulk |
| Threshold angle | `support_threshold_angle` | **`30°`** | **`28°`** | **`30°`** | **`30°`** | Supports steep crowns without triggering on `45°` chamfers/teardrops |
| On build plate only | `support_on_build_plate_only` | **`1`** *(ON)* | **`1`** *(ON)* | **`1`** *(ON)* | **`1`** *(ON)* | Prevents scarring lower curves & keeps captive hex-nut pockets clean *(toggle `0` only if needed)* |
| Don't support bridges | `bridge_no_support` | **`1`** *(ON)* | **`1`** *(ON)* | **`1`** *(ON)* | **`1`** *(ON)* | Stops supports leaking into short `≤ 8 mm` bridges & hex-nut roofs |
| Remove small overhangs | `support_remove_small_overhang` | `1` (ON) | `1` (ON) | `1` (ON) | `1` (ON) | Eliminates tiny fused micro-dots |
| Independent support layer height | `independent_support_layer_height` | **`1`** *(ON)* | **`1`** *(ON)* | **`1`** *(ON)* | **`1`** *(ON)* | **Critical:** lets OrcaSlicer honor exact `0.31`/`0.33`/`0.28 mm` Z gaps instead of snapping to layer multiples! |
| Top Z distance | `support_top_z_distance` | **`0.31 mm`** | **`0.33 mm`** | **`0.28 mm`** | **`0.32 mm`** | Main anti-fusion gap (stock `0.20–0.24 mm` welds PETG-HS solid!) |
| Bottom Z distance | `support_bottom_z_distance` | **`0.31 mm`** | **`0.33 mm`** | **`0.30 mm`** | **`0.32 mm`** | Keeps bottom of any everywhere-support releasable |
| Support/object XY distance | `support_object_xy_distance` | **`0.78 mm`** | **`0.85 mm`** | **`0.80 mm`** | **`0.80 mm`** | Prevents side-wall fusion (stock `0.35–0.45 mm` welds vertical walls) |
| Top interface layers | `support_interface_top_layers` | **`2`** | **`3`** | **`2`** | **`2`** | Forms a stiff peel-off raft that detaches in one piece |
| Bottom interface layers | `support_interface_bottom_layers` | `2` | *(default)* | `2` | *(default)* | Clean lift-off when `build_plate_only = 0` is used |
| Interface pattern | `support_interface_pattern` | `rectilinear` | `rectilinear` | `rectilinear` | `rectilinear` | Parallel lines peel cleanly along one direction |
| Top interface spacing | `support_interface_spacing` | **`0.65 mm`** | **`0.75 mm`** | **`0.75 mm`** | **`0.75 mm`** | Reduces bonded contact area by ~45% vs stock `0.40 mm` |
| Bottom interface spacing | `support_bottom_interface_spacing` | `0.65 mm` | *(default)* | `0.75 mm` | *(default)* | Matches top interface release on lower surfaces |
| Support interface flow ratio | `support_interface_flow_ratio` | **`0.90`** | **`0.85`** | **`0.85`** | **`0.90`** | Light under-extrusion makes interface strands brittle & non-stick |
| Interface speed | `support_interface_speed` | **`40 mm/s`** | **`35 mm/s`** | **`35 mm/s`** | **`40 mm/s`** | Gives the `100%` cooling fan time to solidify interface before model lands |
| Interface not for body | `support_interface_not_for_body` | `1` (ON) | `1` (ON) | `1` (ON) | `1` (ON) | Keeps interface raft strictly under supported overhangs |
| Tree support wall loops | `tree_support_wall_count` | **`1`** | **`1`** | **`1`** | — | Single-wall flexible trunks crush & peel easily with needle-nose pliers |
| Tree support tip diameter | `tree_support_tip_diameter` | **`1.0 mm`** | **`0.8 mm`** | **`0.8 mm`** | — | `1.0 mm` gives crisp overhang edge support; `0.8 mm` snaps off lightest |
| Base pattern / spacing *(Snug)* | `support_base_pattern` / `_spacing` | — | — | — | `rectilinear` / `3 mm` | Open accordion base compresses easily with flush cutters |

### 3.2 Companion Process Settings (Quality & Speed Tab)

| OrcaSlicer UI Setting | JSON Key | `0.20 mm` Support Presets | `0.16 mm` Support Preset | Purpose |
|---|---|---:|---:|---|
| Layer height / L1 height | `layer_height` / `initial_layer_print_height` | `0.20` / `0.20 mm` | `0.16` / `0.20 mm` | Standard structural vs fine shell detail |
| Wall generator & sequence | `wall_generator` / `wall_sequence` | `arachne` / `Inner/Outer` | `arachne` / `Inner/Outer` | Inner wall anchors outer overhang perimeter |
| Walls / Top / Bottom / Infill | `wall_loops` / `top_` / `bottom_` / `sparse_infill_density` | `4` / `5` / `5` / `25–30%` gyroid | `4` / `5` / `5` / `20%` gyroid | Rigid mechanical walls without excess heat buildup |
| Bridge flow / Overhang flow | `bridge_flow` / `overhang_flow_ratio` | **`0.95`** / **`0.95`** | **`0.95`** / **`0.95`** | Prevents swollen droopy PETG-HS strands from welding onto support interface |
| Detect overhang walls | `detect_overhang_wall` | `1` (ON) | `1` (ON) | Triggers overhang speed & `100%` fan rules |
| Slow down for overhangs | `enable_overhang_speed` | `1` (ON) | `1` (ON) | Enables graduated overhang deceleration |
| Overhang speeds (`10–25%` / `25–50%` / `50–75%` / `75–100%`) | `overhang_1_4_speed` .. `overhang_4_4_speed` | **`60 / 40 / 25 / 20 mm/s`** | **`60 / 40 / 25 / 20 mm/s`** | Gives the cooling fan time to freeze PETG-HS bridges over the `0.31–0.33 mm` gap |
| Slow down for curled perimeters | `slowdown_for_curled_perimeters` | `1` (ON) | `1` (ON) | Prevents PETG-HS corner curl on steep overhangs |
| Bridge speed | `bridge_speed` | `30–35 mm/s` | `30 mm/s` | Taut, clean bridging across support interfaces |

---

## 4. Mandatory Companion PETG-HS Filament Settings

> **WARNING — Do NOT skip the filament settings!**
> Even the best `SLIM30+` process settings **will fuse solid** if your filament profile prints PETG-HS at `250 °C` with `30%` fan on support interfaces. Always pair the support presets above with **[`CotBot_Filament_PETG-HS_0.4mm.json`](CotBot_Filament_PETG-HS_0.4mm.json)** (or copy these cooling & temperature settings into your own PETG-HS filament profile):

| OrcaSlicer Filament Setting | JSON Key | Value | Why It Prevents Support Fusion |
|---|---|---:|---|
| **Nozzle temperature (steady)** | `nozzle_temperature` | **`235 °C`** | Lower melt enthalpy than `245–255 °C` cuts inter-layer welding across the Z gap dramatically while retaining full PETG-HS part strength |
| **Nozzle temp (First Layer)** | `nozzle_temperature_initial_layer` | **`245 °C`** | Strong PEI first-layer adhesion for both part & slender 1-wall tree bases |
| **Bed temperature (L1 / steady)** | `hot_plate_temp_initial_layer` / `hot_plate_temp` | **`80 °C` / `75 °C`** | Prevents warping without overheating lower support trunks |
| **Flow ratio** | `filament_flow_ratio` | **`0.95`** | Eliminates PETG-HS die-swell over-extrusion that narrows Z/XY support clearances |
| **Max volumetric speed** | `filament_max_volumetric_speed` | **`16 mm³/s`** | Keeps high-speed PETG melt temperature & extrusion pressure consistent |
| **Support interface fan speed** | `support_material_interface_fan_speed` | **`100%`** | **#1 most important setting!** Freezes the top interface skin solid before the model bridges over it |
| **Force cooling for overhangs & bridges** | `enable_overhang_bridge_fan` | **`1` (ON)** | Activates full cooling immediately when printing onto support interfaces |
| **Overhang / bridge fan speed** | `overhang_fan_speed` | **`100%`** | Solidifies the underside of the supported model wall immediately so it cannot weld |
| **Overhang fan threshold** | `overhang_fan_threshold` | **`10%`** | Triggers cooling early on curved undersides |
| **Normal min / max fan speed** | `fan_min_speed` / `fan_max_speed` | **`20%` / `50%`** | Keeps normal layer-to-layer part bonding strong (no delamination!) |
| **No cooling for first N layers / Full at** | `close_fan_the_first_x_layers` / `full_fan_speed_layer` | **`3` / `4`** | Rock-solid PEI bed adhesion |
| **Retraction length / speed / deretract** | `filament_retraction_length` / `_speed` / `filament_deretraction_speed` | **`0.8 mm` / `35` / `30 mm/s`** | Prevents PETG-HS blobs/strings from bridging across the `0.78–0.85 mm` XY gap |
| **Z-hop / Wipe while retracting** | `filament_z_hop` / `filament_wipe` / `filament_wipe_distance` | **`0.4 mm` / `1` / `2.0 mm`** | Prevents nozzle knocking over slender `1`-wall `tree_slim` trunks |

---

## 5. Programmatic Reuse in Future CAD & `.3mf` Exporter Scripts

All PETG-HS support dictionaries are exported as reusable Python constants from **`3D-print/export_all_3mf.py` *(in source CAD repository)***. Any future CotBot or custom `build123d` `.3mf` exporter can import and apply them directly to per-object `Metadata/model_settings.config`:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "3D-print"))
from export_all_3mf import (
    PETG_TREE_SUPPORT_SLIM30_PLUS,             # 0.20 mm SLIM30+ (build plate only)
    PETG_TREE_SUPPORT_SLIM30_PLUS_EVERYWHERE,  # 0.20 mm SLIM30+ (everywhere)
    PETG_TREE_SUPPORT_SLIM30_ULTRA,            # 0.20 mm SLIM30-ULTRA (build plate only)
    PETG_TREE_SUPPORT_SLIM30_ULTRA_EVERYWHERE, # 0.20 mm SLIM30-ULTRA (everywhere)
    PETG_TREE_SUPPORT_016_BUILD_PLATE,         # 0.16 mm SLIM30-ULTRA (build plate only — safe for hex-nut pockets!)
    PETG_TREE_SUPPORT_016_EVERYWHERE,          # 0.16 mm SLIM30-ULTRA (everywhere)
    PETG_SNUG_SUPPORT_BUILD_PLATE,             # 0.20 mm T4 Snug (flat overhangs, build plate only)
    _inject_model_settings,
)

# Example: embed SLIM30+ per-object support overrides into a new Profile D .3mf part
_inject_model_settings(
    Path("3D-print/custom/my_new_bracket.3mf"),
    profile_id="D",
    overrides=PETG_TREE_SUPPORT_SLIM30_PLUS,
)
```

---

## 6. Design-First Rule & Validated PETG-HS CAD Tolerances

Before turning on supports for a new CAD part, apply the CotBot Phase 2 geometry patterns that reduced Core Desktop Hybrid CotBot to **only `2.55 g` of supports across the entire robot** (and `0.00 g` on `neck_yoke.3mf` and all `15` `hybrid/` parts):

1. **Horizontal Bearing Bores (`6808-2RS` / `Ø52 mm`):** Use a **full `45°` pointed teardrop** above the horizontal centerline (`Ø52.28 mm`, `BEARING_FIT_HORIZ = 0.28`) + a **`0.5 mm × 45°` mouth lead-in chamfer** → **`0.00 g` supports** and tight zero-play press-fit.
2. **Vertical Bearing Bores (`base_top_plate`, Pan Drive Cartridge):** **`Ø52.35 mm`** (`BEARING_FIT = 0.35`) + **`0.5 mm × 45°` mouth lead-in chamfer** (`39.84 mm` inner-race journals fit directly).
3. **Internal Screw Mounts (Zero Overhangs, Zero Supports):** On hard-to-reach vertical walls, use **captive `DIN 934 M3` steel hex-nut pockets** (`5.80 mm` AF channel, `2.70 mm` slot height, `120°` V-back, `45°` pointed teardrop `Ø3.4 mm` bore): top-drop slots open straight up (`0` roof), while horizontal side-slide slots use a **self-supporting `45°` pointed gable roof** (`1.35 mm` rise across `2.70 mm`) + **bottom-cheek-only `0.34 mm` snap-detent nib** (`helpers.py::pyramid_captive_m3_nut_boss`) — and **always keep `support_on_build_plate_only = 1`** so no support leaks into the `2.7 mm` nut slot! On wide-open flat bed-parallel walls (like `head_rear`'s 6 rear-wall bosses), prefer straight-down vertical brass heat-set inserts instead of horizontal side slots to avoid `5.8 mm` open-mouth roof bridges.

---

## 7. Quick Field Troubleshooting (`PETG-HS` Supports)

| Symptom | First Adjustment | Second Adjustment |
|---|---|---|
| **`SLIM30+` still feels slightly sticky on a thick rigid pocket** | Switch directly to **`SLIM30-ULTRA`** (`top_z: 0.33`, `xy: 0.85`, `3L @ 0.75`, `0.85` flow, `35 mm/s`, `0.8 mm` tip) | Drop steady nozzle temp `5 °C` (`235 → 230 °C`) and verify `support_material_interface_fan_speed = 100%` |
| **Bottom overhang surface above support looks slightly saggy/stringy** | Use **`SLIM30+`** (tighter `0.31 Z / 0.65 spc / 1.0 tip`) or tighten `support_top_z_distance` by `-0.02 mm` | Confirm `overhang_fan_speed = 100%`, `bridge_flow = 0.95`, and dry filament (`60 °C`, `4 h`) |
| **Slender `1`-wall tree trunks wobble or get knocked over on tall parts** | Increase `tree_support_wall_count` from `1 → 2` (or add a `4 mm` outer brim to the support base) | Verify `filament_z_hop = 0.4 mm` and `avoid_crossing_wall = 1` |
| **Supports sneak inside captive hex-nut slots or wire ducts** | Set **`support_on_build_plate_only = 1`** and **`bridge_no_support = 1`** | Raise `support_threshold_angle` from `28° → 30°` or paint a support blocker on the slot |
| **Normal/Snug support scars the lower half of a round hole** | Never use `normal` supports inside circular bores — switch to **`SLIM30+` / `SLIM30-ULTRA`** (`tree_slim`, `build_plate_only = 1`) | Better yet: add a `45°` teardrop roof in CAD for `0.00 g` supports! |
