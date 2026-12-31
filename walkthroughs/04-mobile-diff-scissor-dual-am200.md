# Walkthrough 04 — Full Mobile Diff-Drive + Scissor Lift + Dual `AM-ARM200` (`mobile_am200`)

**Configuration:** `mobile_am200` · **Height:** `1,197–1,552 mm` (`355 mm` lift · up to `174 cm` arm reach!) · **Footprint:** `592 × 508 mm` (`544 mm` track) · **DOF:** `19-DOF` (`cotbot_mobile_am200_ard`)  
**Estimated DIY COTS Cost:** **`$2,598.26 USD`** Dual `AM-ARM200` *(`$2,619.76` w/ HRI Stereo Audio Kit; `$2,318.26` Single Arm; `$2,038.26` No Arms Yet; incl. `2× ZS-X11H` + `Nucleo-G474RE/G431RB` + `TJA1051` CAN-FD + `INA226` + deterministic Base `BNO085` IMU + Front & Rear `35°` `VL53L5CX` `8×8` cliff/obstacle ToFs [`MOB-013`] + wide-input `9–36 V → 5 V/5 A` buck, `XH-M609` LVC & `4-Way` blade fuse power-split harness on modular 3DP lower-deck trays; excl. user SBC & upper mezzanine LiDAR)*  
**Synced BOM:** [`../mechanical/bom/bom-04-mobile-am200-full.md`](../mechanical/bom/bom-04-mobile-am200-full.md) · **Schematic:** [`../mechanical/schematics/04-full-mobile-am200.md`](../mechanical/schematics/04-full-mobile-am200.md) · **Interactive Customizer:** [`../configurator/index.html`](../configurator/index.html)

---

## 1. Fixed Mobile Stack Architecture (`-54 mm` Lower CG vs. `v01.00`!)

On Full Mobile, BOTH **`2×` isolated `4S` LiFePO4 battery plinths** and the **full `90 mm` Edge-AI SBC plinth** are **mandatory** (`482 mm` 5-tier torso above `Z_PLAT`):
1. **Domain 3 — Mobility & Lift (`25.6 V 24 Ah 8S4P` / `30 Ah` LiFePO4):** 2-Deck Compliant Rocker BLDC Hub Diff-Drive Base (`230 mm`, `180 mm` battery bay w/ `29.0 mm` top + `32.5 mm` rear wire clearance, Option 1: `2× Ø165 mm` `24 V`/`36 V` hub wheels + `2× ZS-X11H` / `JYQD` Hall BLDC drivers [opt. quiet-FOC upgrades]; swappable Option 2: `NEMA 23` + `TB6600` + `3.125:1` geared rocker or 4WD omni pods) + `6× 60 mm 2020` Sensor-Mezzanine mounting standoffs (`mobility_lift_standoffs`) + Zero-Bending `NEMA 23 + TR12×2` Motorized Scissor Lift incl. lower baseplate `mobility_upper_deck` (`536–891 mm`, pre-drilled for opt. `VL53L4CD` height ToF).
2. **Domain 2 — Dual [`AM-ARM200`](https://github.com/liyiteng/AM-ARM) Arms (`12 V` Isolated; based on `liyiteng/AM-ARM`, Apache-2.0):** `plinth_mobility` (`44 mm`, `12× M6`) + `batt #2` (`86 mm`, dedicated `4S 18–24 Ah` LiFePO4) + `dcdc` (`78 mm`, `3× 90° LTC3780` + `2× 6015` fans) + unified **`+210 mm` bolted `2020` Arm Wing Pedestal Towers** (100% shared 1:1 with Tabletop Walkthrough `02`!).
3. **Domain 1 — Head, Quiet Base & Edge-AI Compute (`12 V` Isolated):** `batt #1` (`86 mm`, `4S` LiFePO4 + single `KCD4-203` `SW1` rocker) + `sbc` (`90 mm`, Full Edge-AI w/ rear `4010` fan + dual Pmods + optional HRI Stereo Audio Kit) + `base` (`98 mm`, Quiet `ESP32-P4-Core` + `2× INMP441` + Radar) + `250 mm` Yoke + `ard-mod` `5"` `72 mm` Stereo Head.

---

## 2. Complete Fabrication Totals (Zero Bending, Zero Welding)

- **3D Prints (PETG-HS, `~7× 1 kg` spools total):** All `hybrid/`, `common/`, `head-ard-mod/`, `am-arm200/` (`×2` sets), and `mobility-diff-base/` `.3mf` files (`~222.8 g` total supports across the entire `19-DOF` robot!).
- **Laser-Cut Plates:**
  - `3.0 mm` (`hybrid-3mm/`): `17` physical panels (`5× common_panel_base_grid.dxf` + front/back + `2×` base top)
  - `5.0 mm` 6061-T6 Al (`mobility-scissor-tabletop-5mm/`): **`37` physical plates** (`14` 2-deck base incl. `4×` stacked `hub_axle_clamp.dxf` + `14` scissor lift incl. `mobility_upper_deck` + `9` unified `+210 mm` arm towers).
- **Unified `2020`/`2040` Cut List:** `5 × 1000 mm` European `2020` bars cut into `4× 380` (scissor rails) + `4× 180` (`180 mm` battery-bay pillars) + `6× 60` (mezzanine standoffs) + `8× 205` (arm towers) = **`4,240 mm`**; `2 × 1000 mm` `2040` bars cut into `1× 310` (scissor crossbeam) + `8× 125` (paired `45°` caster risers) = **`1,310 mm`**.

---

## 3. Integration & Height-Safe Bring-Up

1. Complete **Walkthrough `03`** (2-Deck Base + `60 mm` Standoffs + Scissor Lift) and test the mobility base **lifted off the floor on blocks** (`JD2912` E-Stop cut, `ZS-X11H` `VR` RC-filter deadband & zero-speed `ZF` reverse, and unloaded `KW12` upper/lower scissor homing via the `±3.5 mm` bracket slots) before bolting the torso on top.
2. Bolt **`plinth_mobility`** (`12 × M6`) and both **`+210 mm` arm towers** (`16 × M5 × 16` SHCS) straight onto `scissor_mount_plate.dxf`; wire each `AM-ARM200` arm with the **2-Zone Parallel Power Trunk** (`18 AWG` direct to `J1`/`J2`, `16 AWG` to `J3`, `1000 µF / 25 V` base cap, stock `22 AWG` daisy chain only on `J4–J7` — never pull `8–14 A` through `J1`'s `5264-3P` pins!).
3. Route the pinch-free signal umbilical (`GND`, `CAN-FD`, `USB/Eth`, `E-Stop`) in `Ø12–16 mm` spiral wrap out `plinth_mobility`'s rear portal through `scissor_mount_plate` (`Y = +175`, strictly behind the `Y = +165` scissor pivot!) into `mobility_upper_deck` (`Y = +216`) and down the Left Signal Chimney `(-122, +145)`.
4. **3-Pack Charging Harness & Anti-Mixup Procedure:** Permanently color-label both torso rear barrel jacks **`14.6 V 4S · MAX 5 A`** (`batt #1` & `batt #2`: orient `≤ 76 mm` side vertically `Z`, route cables out **`+X` right**, `XH-M609` `11.2 V / 12.4 V`, shut down Linux before flipping `SW1` `BATT / OFF / WALL`, charge independently w/ `SW1 = OFF` [or `WALL`] via the `7.5 A`-fused barrel jack using `14.6 V 4–5 A` CC/CV LiFePO4 chargers) and the mobile base rear grommet plug **`29.2 V 8S ONLY · BREAKER OFF TO CHARGE`** (press E-Stop → flip `30 A` breaker `OFF` → charge via native BMS lead w/ `29.2 V ≤ 5–8 A` CC/CV LiFePO4 charger → unplug before turning breaker `ON`). **Never mix `14.6 V` and `29.2 V` chargers** (full guide: [`../mechanical/assembly-guide/wiring-and-electronics.md`](../mechanical/assembly-guide/wiring-and-electronics.md)).
5. Enforce Nav2 height-aware velocity interlocks (`bed/desk ≤ 0.8 m/s`, `kitchen ≤ 0.4 m/s`, `high_shelf ≤ 0.2 m/s`) and validate the ROS 2 workspace: `python3 ../software/ros2/tests/validate_ros2_workspace.py`.
