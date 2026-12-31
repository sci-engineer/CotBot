# Walkthrough 01 — Core Hybrid Desktop (`core`, Minimum 4-Tier Stack)

**Configuration:** `core` · **Height:** `~558 mm` (`371 mm` 4-tier hybrid stack) · **Footprint:** `240 × 220 mm` · **DOF:** `2-DOF` (`cotbot_desktop_ard`)  
**Estimated DIY COTS Cost:** **`$739.71 USD`** default *(tethered `Mean Well LRS-150-12` `12 V` SMPS + HRI Stereo Audio Kit in minimal SBC plinth; `$717.71` without SMPS; `$696.21` bare without audio/SMPS; `$795.71–$817.21` full cordless + Edge-AI SBC ready)*  
**Synced BOM:** [`../mechanical/bom/bom-01-core-hybrid-desktop.md`](../mechanical/bom/bom-01-core-hybrid-desktop.md) · **Schematic:** [`../mechanical/schematics/01-core-hybrid-desktop.md`](../mechanical/schematics/01-core-hybrid-desktop.md) · **Interactive Customizer:** [`../configurator/index.html`](../configurator/index.html)

---

## 1. Architecture Overview (Bottom → Top)

1. **`plinth_bottom_cover` (`19 mm`):** Holeless flat bottom desk cover (`cheek_19mm_bottom_{left,right}` + `3× 3.0 mm` panels).
2. **`batt` (`86 mm`, ONLY tier with a front rocker):** Default **tethered mode** carries ONLY single `KCD4-203` rocker (`SW1: BATT / OFF / WALL XT60` at `X = +76`), `25 A` blade fuse + `10SQ045` diode + `7.5 A` barrel charge fuse/cap, and rear `XT60E-M` inlet powered by **`Mean Well LRS-150-12` (`12 V 12.5 A 150 W` SMPS)** — drop in a `4S 18–24 Ah` LiFePO4 pack + LVC/MOSFET + INA226 anytime for cordless operation!
3. **`dcdc` (`78 mm`, Active-Cooled Multi-Rail Power):** `3× 90° LTC3780` (`14 A`), `5 V 5 A` buck, `2× 6015` PWM fans, `EMC2101` I2C fan controller, `2×` rear `XT60E-M` outputs.
4. **`sbc` (`90 mm`, ALWAYS Included in Core!):** Default **minimal mode** carries right-corridor Buck-Boost DC-DC + optional **HRI Stereo Audio Kit** (`2× 52 mm 10 W` speakers in overhang-free heat-insert `sbc_speaker_enclosure.3mf` w/ open `30 × 44.6 mm` central air duct + `12 V TPA3110` amp fed directly by Head shielded stereo line-out, zero USB DAC!). Add rear `4010` fan + `2×` Pmods + your chosen SBC (`RPi 5` / `Jetson Orin` / `UNO Q` / `VENTUNO Q`) anytime.
5. **`base` (`98 mm`, Quiet Acoustic Zone — ZERO rockers, ZERO speakers, ZERO fans!):** `Waveshare ESP32-P4-Core-DEV-KIT` + `74AHCT126` 3-bus servo driver, `Waveshare USB 3.2 Hub`, `2× INMP441` stereo mics (`112 mm` baseline) + optional `HLK-LD2420` radar on overhang-free heat-insert `base_front_sensor_bar.3mf`, `USB3-GbE → Rear RJ45`, `2×` rear 4-pin Molex, and 3-piece Pan Drive Cartridge.
6. **`neck_yoke` (`250 mm`, `0.00 g` supports) + Flagship `ard-mod` `5"` Stereo Head:** `Arduino UNO Q` + **Media Carrier (`ASX00083`) ONLY**, `5"` IPS DSI touch LCD, symmetric **`72 mm` stereo `IMX219`** w/ twin magnetic N52 shutters, centered `VL53L5CX` ToF, floor `BNO085/BNO086` IMU, dual quiet `4010`/`4020` `5 V` PWM ceiling fans, and `CAN-FD`.

---

## 2. Fabrication Checklist

- **3D Prints (PETG-HS, `~2× 1 kg` spools, only `2.55 g` total supports on `head_rear.3mf`!):**
  - `hybrid/base/`: all `5` files (cheeks + 3-pc Pan Cartridge)
  - `hybrid/cheeks/`: `cheek_{19mm_bottom,86mm,78mm,90mm}_{left,right}.3mf` (`8` files)
  - `hybrid/trays/`: `tray_base_{hub,ctrl,eth,usb_clamp}`, `base_front_sensor_bar`, `base_molex_bezel`, `tray_dcdc_ltc` (`×3`), `tray_dcdc_{5v_buck,pwm}`, `tray_sbc_{dcdc,amp}`, `sbc_speaker_enclosure` (plus `tray_sbc_grid_adapter`, `tray_batt_ctrl`, `batt_grid_clamp ×3` when upgrading)
  - `common/`: `neck_yoke`, `bearing_crown_cover ×2`, `head_rear`, `head_floor_tray_imu`, `pan_{pinion,wheel_hub,clamp_ring,inner_spacer,stop_dog}`, `tilt_{pinion,wheel,hub_left,clamp_washer}`, `yoke_{cover,wire_cover}`, `left_arm_cover`, `dc_jack_clamp`, `plinth_io_plate`
  - `head-ard-mod/`: all `7` files (`ard_lcd_clip ×4`, `ard_camera_shutter ×2`, `ard_uno_q_clamp_clip ×2`)
- **Laser-Cut `3.0 mm` Panels (`hybrid-3mm/`, Birch Ply / Cast Acrylic / POM — NEVER ABS/PVC):**
  - `4× panels/common_panel_base_grid.dxf` (`75 × M3` floor shared by `base`, `sbc`, `dcdc`, `batt`!)
  - `base/base_top_{lower,upper}.dxf`, `panels/{base,sbc,dcdc,batt}/panel_{front,back}.dxf`, and `panels/plinth_bottom_cover/panel_{base,front,back}.dxf` (`17` physical panels total).

---

## 3. Pre-Assembly Bench Checks & Assembly Sequence

1. **Pre-Trim All Regulators Unloaded:** Calibrate `LTC3780` outputs to `12.00 V`, `5 V 5 A` buck to `5.05 V`, and assign Feetech/Waveshare servo IDs (`Pan = ID 1`, `Tilt = ID 2`) BEFORE mounting.
2. **Install Heat-Set Inserts (Head, Yoke & 2 Overhang-Free Sensor/Speaker Parts Only — ZERO Shell Brass Inserts!):** Press straight-down `M3` inserts into `sbc_speaker_enclosure` (`8×`), `base_front_sensor_bar` (`4×`), `head_rear` rear wall (`6×`), `neck_yoke`, and `pan_wheel_hub`. Drop captive `DIN 934` `M5`/`M3` steel hex nuts into hybrid cheeks and `head_rear` side walls (`14×`).
3. **Assemble Tiers & Stack:** Build `plinth_bottom_cover → batt → dcdc → sbc → base` via `M5 × 20 mm` corner/perimeter bolts; route rear trunk cables (`(0, +72)`) and coaxial neck loom through `Ø22.4 mm` `tilt_hub_left`.
4. **Verify Firmware & Software:** Run `software/firmware/tests/run_phase1_tests.py` and `software/host-libraries/tests/run_host_tests.py`, then test pan/tilt, `72 mm` stereo stream, quiet base mics, and SBC stereo playback!
5. **Optional Cordless `4S` Battery Charging Harness Note:** When installing a `12.8 V` `18–24 Ah` `4S` LiFePO4 pack (`≤ 174 × 114 × 76 mm`, e.g., `4S3P` `32650` `~145 × 105–110 × 75 mm`), orient the `≤ 76 mm` axis vertically (`Z`), exit the `XT60` & charge leads toward **`+X` (right)** (`29–38 mm` open room — never across the top face!), use thin `~1.5–2.0 mm` Velcro straps + low-profile/button-head `M3` screws on the tier above, program `XH-M609` LVC to **`11.2 V` cutoff / `12.4 V` reconnect**, shut down Linux before flipping `SW1` (`BATT / OFF / WALL` — break-before-make power-cycles the robot), and charge (`SW1 = OFF`, or `SW1 = WALL` while running tethered) via the `7.5 A`-fused rear `5.5 × 2.1 mm` barrel jack strictly with a dedicated **`14.6 V` (`4S` LiFePO4 CC/CV) `≤ 4–5 A` charger** (never exceed `5 A` on a barrel jack; see [`../mechanical/assembly-guide/wiring-and-electronics.md`](../mechanical/assembly-guide/wiring-and-electronics.md)).
