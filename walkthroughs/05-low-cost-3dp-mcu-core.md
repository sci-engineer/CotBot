# Walkthrough 05 — Low-Cost Core-Only 100% 3D-Printed `ESP32-P4` Desktop (`mcu_core`)

**Configuration:** `mcu_core` · **Height:** `~314 mm` · **Footprint:** `240 × 220 mm` · **DOF:** `2-DOF` (`cotbot_desktop_mcu`)  
**Estimated DIY COTS Cost:** **`$427.38 USD`** w/ optional `12 V 8 A (96 W)` `5.5 × 2.1 mm` barrel DC wall adapter *(`$411.38` without PSU; `CA$589.04 / ₹28,547` w/ PSU)*  
**Synced BOM:** [`../mechanical/bom/bom-05-low-cost-3dp-mcu-core.md`](../mechanical/bom/bom-05-low-cost-3dp-mcu-core.md) · **Schematic:** [`../mechanical/schematics/05-low-cost-mcu-core-3dp.md`](../mechanical/schematics/05-low-cost-mcu-core-3dp.md) · **Interactive Customizer:** [`../configurator/index.html`](../configurator/index.html)

---

## 1. Zero Laser Cutting — Strictly Core-Only Desktop Companion

Designed for budget makers, students, and schools who ONLY have a standard `250 × 250 mm` FDM 3D printer (zero laser-cut panels required!):
- **Monolithic 100% 3D-Printed Base:** Uses `base_shell.3mf` + `base_top_plate.3mf` + holeless `19 mm` `plinth_bottom_cover.3mf` from `mechanical/3d-print/low-cost-mcu-core-3dp/` paired with the shared `250 mm` support-free `neck_yoke.3mf`, `head_rear.3mf`, and rodless `6808-2RS` pan/tilt gears from `mechanical/3d-print/common/`.
- **Head Compute:** `Waveshare ESP32-P4-NANO-WIFI6-DB` + `4.3"` capacitive DSI LCD + `Arducam OV5647` AF CSI camera (w/ magnetic N52 privacy shutter) + `VL53L5CX` ToF + `HLK-LD2420` radar + `2×` chin `INMP441` mics + floor `BNO085` IMU + ceiling `3 W` cavity speaker.
- **Recommended `12 V` DC Wall Power (`PSU-003`):** Plug any UL/CE-listed **`12 V 6–8 A` (`72–96 W`)** desktop AC-DC adapter (e.g., **Mean Well `GST90A12-P1M`** `6.67 A 80 W` or standard `12 V 8 A` brick) with a **`5.5 × 2.1 mm` center-positive barrel plug** directly into `base_shell`'s rear `DC-099` (`10 A` rated) jack `J1` (`< 6 A` worst-case pan+tilt stall + head draw).
- **Scope Note:** `mcu_core` is strictly Core-only (no plinths, no arms, no mobility). If you plan to expand to SBC plinths, `AM-ARM200` arms, or mobility later, start with **Walkthrough `01`** (`core` Hybrid).

---

## 2. Print & Assembly Quick Steps

1. **Print (`~2× 1 kg` PETG-HS spools, `2.55 g` supports on `head_rear.3mf` only):**
   - Print all `23` `.3mf` files in `mechanical/3d-print/low-cost-mcu-core-3dp/` (`lcd_clip ×4`, `adaptor_{base,lid} ×2`; pick 1 MCU tray: `mcu_tray_nano.3mf`).
   - Print the `18` shared core parts from `mechanical/3d-print/common/` (`neck_yoke`, `bearing_crown_cover ×2`, `head_rear`, `head_floor_tray_imu`, pan/tilt gears & hubs, `yoke_{cover,wire_cover}`, `left_arm_cover`, `dc_jack_clamp`).
2. **Pre-Trim Regulators & Build 5V-Blocking USB Adaptors:** Set `LTC3780` to `12.00 V` and `5 V 5 A` buck to `5.05 V` unloaded; assemble `2×` right-angle 5 V power-blocking USB-A adaptors (`adaptor_base`/`adaptor_lid`) so Hub `USB1`/`USB2` never back-feed VBUS.
3. **Assemble Base → Yoke → Head & Power On:** Press `4× 6808-2RS` bearings, seat `ST3215-HS` pan (`ID 1`) & tilt (`ID 2`) servos, route coaxial USB/power/UART wires through `tilt_hub_left`, bolt `plinth_bottom_cover` (`8× M5×20`), plug in the `12 V 8 A` adapter, and flip front-right `SW1` ON!
