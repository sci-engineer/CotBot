# Walkthrough 02 — Single-Plate Tabletop `AM-ARM200` (`tabletop_am200`, Unified 5-Tier Torso)

**Configuration:** `tabletop_am200` · **Height:** `~692 mm` *(w/ 18 mm feet · `+210 mm` towers)* · **Footprint:** `600 × 330 × 5.0 mm` 6061-T6 Al · **DOF:** `16-DOF` (`cotbot_tabletop_am200_ard`)  
**Estimated DIY COTS Cost:** **`$1,503.36 USD`** default Dual `AM-ARM200` tethered w/ `Mean Well LRS-350-12` `12 V 29 A` SMPS *(`$1,524.86` w/ HRI Stereo Audio Kit; `$1,223.36` Single Arm; `$943.36` Rig Only; `$1,651.36` Full Cordless w/ `2× 4S` batteries + Full SBC)*  
**Synced BOM:** [`../mechanical/bom/bom-02-tabletop-am200-tethered.md`](../mechanical/bom/bom-02-tabletop-am200-tethered.md) · **Schematic:** [`../mechanical/schematics/02-tabletop-dual-am200.md`](../mechanical/schematics/02-tabletop-dual-am200.md) · **Interactive Customizer:** [`../configurator/index.html`](../configurator/index.html)

---

## 1. Zero-Waste Unified 5-Tier Design (`1:1` Mobile Upgrade!)

In `CotBot™ v02.00`, Tabletop carries the **EXACT SAME 5-tier hybrid torso shells** (`plinth_mobility + batt #2 + batt #1 + dcdc + sbc + base + Yoke + ard-mod Head`) and the **EXACT SAME `+210 mm` bolted cross-braced `2020` Arm Wing Pedestal Towers** as Full Mobile (`Walkthrough 04`):
- **Single Calibration Plate (`600 × 330 × 5.0 mm` 6061-T6 Al):** Keeps `T_head_to_left_arm` and `T_head_to_right_arm` permanently known to `±0.1 mm` with zero splice seams.
- **Optional Batteries & Optional SBC on Tabletop:** Keep `batt #1` & `batt #2` shells empty of LiFePO4 packs (rockers + `25 A` fuse/diode protection only) and power both rear `XT60E-M` inlets directly from **`Mean Well LRS-350-12` (`12 V 29 A 350 W` SMPS)** via dual `12 AWG XT60` pigtails (`LRS-200-12 17 A` suffices for single arm; `LRS-450-12` if adding an AGX Orin)! Or drop in `2× 4S` LiFePO4 packs + SBC fan/Pmods anytime.

---

## 2. Fabrication Checklist

- **3D Prints (PETG-HS, `~5× 1 kg` spools for Dual Arms):**
  - All Core Hybrid parts from Walkthrough `01` (omit `cheek_19mm_bottom_*`; add second pair of `cheek_86mm_{left,right}.3mf` for `batt #2`)
  - `mobility-diff-base/`: `plinth_mobility.3mf` (`×1`, `0.00 g` sup) + `arm_riser_collar.3mf` (`×4`, `0.00 g` sup)
  - `am-arm200/`: all `8` `.3mf` arm links (`×2` sets for Dual, `×1` for Single; `~660 g` PETG-HS + `88.65 g` supports per arm)
- **Laser-Cut Plates:**
  - `3.0 mm` (`hybrid-3mm/`): `17` physical panels (`5× common_panel_base_grid.dxf`, `2× base_top`, `base`, `sbc`, `dcdc`, `2× batt` front/back — no bottom cover)
  - `5.0 mm` 6061-T6 Al (`mobility-scissor-tabletop-5mm/`): `tabletop_am200_baseplate_600x330.dxf` (`×1`) + unified `+210 mm` towers (`arm_wing_plate_mobile ×2`, `arm_riser_web_inner ×2`, `arm_riser_web_cross ×4`, `arm_portal_rear_tie_bar ×1` = `10` physical `5.0 mm` plates total!)

---

## 3. Assembly & Bring-Up

1. Bolt `6 × Ø28 × 18 mm` rubber feet under `tabletop_am200_baseplate_600x330.dxf`.
2. Bolt `plinth_mobility` (`12 × M6`) and both `+210 mm` `2020` arm pedestal towers (`8 × 205 mm` `2020` extrusions + `16 × M5 × 16` SHCS + `4 × arm_riser_collar` + `6` shear webs + rear portal tie-bar) straight onto the `600 × 330 mm` plate.
3. Stack `batt #2 → batt #1 → dcdc → sbc → base → yoke → ard-mod head` onto `plinth_mobility` (`8 × M5 × 20 mm`).
4. Mount Left & Right [`AM-ARM200`](https://github.com/liyiteng/AM-ARM) arms *(based on the open-source `liyiteng/AM-ARM` project, Apache-2.0; `3× STS3095` + `4× STS3215` each)* atop the `+210 mm` wings; plug `14 AWG XT60` power into `plinth_dcdc` rear `XT60E-M` outputs and `4-pin Molex` signal harnesses into `base` rear `ESP32-P4` ports! **Important (`AM2-003`):** Do **NOT** power all 7 servos serially through `J1`'s `5264-3P` (`3 A`) plug (`8–14 A` combined load!) — keep `DATA` daisy-chained and wire a **2-Zone Parallel Power Trunk** from the arm base `XT60` tap (`+ 1000 µF / 25 V` cap): `18 AWG` directly to `J1` & `J2`, `16 AWG` upper-arm trunk to `J3`, then stock `22 AWG` daisy chain for light wrist/gripper `J4–J7` (bench load-test one arm at `500 g → 1 kg` first; full diagram in [`../mechanical/schematics/02-tabletop-dual-am200.md`](../mechanical/schematics/02-tabletop-dual-am200.md)).
5. Validate offline kinematics & simulation: `PYTHONPATH=software/host-libraries python3 software/host-libraries/examples/07_am200_and_mobile_scissor_demo.py --sim`.
6. **Optional Cordless `2× 4S` Battery Charging Harness Note:** If populating `batt #1` and `batt #2` with `4S` `12.8 V` `18–24 Ah` packs (`≤ 174 × 114 × 76 mm`), orient each pack's `≤ 76 mm` side vertically (`Z`), exit `XT60`/charge wires toward **`+X` (right)** (zero top-face wires!), set both `XH-M609` LVCs to **`11.2 V` / `12.4 V`**, shut down Linux before flipping `SW1` (`BATT / OFF / WALL` — break-before-make causes a power cycle), and charge each isolated pack independently (`SW1 = OFF`, or `SW1 = WALL` while running tethered) via its `7.5 A`-fused rear barrel jack with a **`14.6 V` `4S` LiFePO4 CC/CV `≤ 4–5 A` charger** (never parallel mismatched packs; see [`../mechanical/assembly-guide/wiring-and-electronics.md`](../mechanical/assembly-guide/wiring-and-electronics.md)).
