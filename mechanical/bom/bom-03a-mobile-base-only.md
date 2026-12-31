# CotBot BOM — 5. Mobile Base Only (2-Deck Diff-Drive ± Scissor Lift + 60 mm Standoffs)

> Standalone 480x480 mm 2-deck Compliant Rocker BLDC Hub Diff-Drive AMR base up to the open sensor plate (Z=230 mm, 180 mm lower battery bay sized for Robu 25.6V 24Ah 8S4P [152x145x~150 mm w/ 29 mm top + 32.5 mm rear wire clearance!] & <=148x210x152 mm 30Ah packs; 20x20 mm M3 deck & vertical 5 mm Al rib rack grids w/ 12 swappable support-free 3DP trays & height-adjustable L-shelves [zero flimsy standoffs!], deterministic Bay 1 Base BNO085 IMU at (0, -170, 52 mm), included Front & Rear 35-deg VL53L5CX 8x8 cliff/pothole/low-obstacle ToF imagers on angle-agnostic bolt-on visor mounts [sweeping 11.3-86.5 cm beyond +-240 bumpers!], wide-input 9-36V->5V 5A logic buck + XH-M609 LVC + 24V 80A JD2912 electromechanical DC E-Stop relay w/ 12 AWG socket + 4-Way ATO/ATC blade fuse power-split harness + 2x ZS-X11H 6-60V / JYQD Hall BLDC drivers + STM32 Nucleo-G474RE/G431RB w/ TJA1051 CAN-FD & INA226 monitor [alt: UNO R4 WiFi] + T-rear E-Stop, native battery charge-port grommet & 30A breaker, 4x 608-2RS rocker pods, 544 mm track — swappable to Option 2 NEMA 23 + TB6600 3.125:1 geared pods on the exact same deck bolts; upper mezzanine LiDAR/RGB-D excluded). Optionally add the zero-bending NEMA 23 + TR12x2 Motorized Double-X Scissor Lift (which includes its lower 480x480 mounting plate mobility_upper_deck w/ crush-proof KW12 lower/upper limit switches, optional VL53L4CD height ToF & aligned (-70, -173) front-left wire grommet straight to Bay 2L MCU) PLUS the 6x 60 mm 2020 mounting standoffs forming the 60 mm Open Sensor Mezzanine (536–891 mm deck height, 355 mm stroke).

- **Target (config):** `mobile_base`
- **Options:** `scissor_lift=False`
- **Included Modules:** `mobility_diff_base` ×1

## Cost Summary

| BOM Section | Unique Parts | Total (USD) | Total (CAD) | Total (INR) |
| :--- | ---: | ---: | ---: | ---: |
| **Electronic BOM** | 8 | $433.40 | CA$597.50 | ₹31,677 |
| **Mechanical BOM** | 5 | $254.00 | CA$351.70 | ₹14,920 |
| **Grand Total** | **13** | **$687.40** | **CA$949.20** | **₹46,597** |

## Electronic BOM

| Part ID | Module | Name | Spec | Qty | Unit (USD) | Total (USD) | Total (CAD) | Total (INR) | Sourcing |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `MOB-001` | `mobility_diff_base` | 25.6V 24Ah 3C (8S4P) / 30Ah 2C (8S2P) LiFePO4 Battery Pack + BMS | Robu Pro-Range IFR 32650 25.6V 24Ah 3C 8S4P (152x145x~150 mm 5.25 kg 21.2V cutoff) OR compact <=148x210x152 mm 30Ah 2C 8S2P (60A XT90 + IEC 3-Pin native charge port) | 1 | $165.00 | $165.00 | CA$228.00 | ₹13,500 | Robu.in / Amazon / AliExpress |
| `MOB-002` | `mobility_diff_base` | 6-6.5-inch (Ø165 mm) 24V 250-350W BLDC Hub Motor Wheel w/ Airless Tyre | Single-shaft Ø16 mm D-flat (14 mm) w/ Hall sensors (24V Robu Yalu 6" OR 36V hoverboard hub both run on 24V w/ ZS-X11H; opt. ZLTECH 4096-CPR) | 2 | $35.00 | $70.00 | CA$96.00 | ₹6,000 | Amazon / AliExpress / Robu.in |
| `MOB-003` | `mobility_diff_base` | BLDC Hall Hub Motor Driver (ZS-X11H 6-60V 400W / JYQD 12-36V 500W) | 2x single-channel 6-60V 16A (400W) Hall BLDC drivers w/ VR PWM + ZF reverse + EL enable + SC speed pulse (opt. quiet-FOC upgrades: 1x ODESC 3.6 Dual / 2x ODESC v4.2 / MKS XDrive / Dual VESC / F1 Hoverboard FOC / F3 ZLAC8015D) | 2 | $14.00 | $28.00 | CA$39.00 | ₹1,900 | Amazon / Probots / Robu.in / AliExpress |
| `MOB-004` | `mobility_diff_base` | Mobility Control MCU (STM32 Nucleo-G474RE / G431RB) + TJA1051 CAN-FD + INA226 + Base BNO085 IMU | Pin-compatible STM32 Nucleo-G474RE / G431RB (FDCAN1 + 5V-tolerant I/O) + TJA1051T/3 CAN-FD breakout + INA226 I2C 0-36V/50A shunt battery monitor + SmartElex/Adafruit BNO085 9-DOF Base IMU on I2C 0x4A (opt. alt MCU: Arduino UNO R4 WiFi w/ CAN 2.0B + Qwiic Wire1) | 1 | $51.00 | $51.00 | CA$70.50 | ₹4,299 | DigiKey / Mouser / Robu.in / Amazon |
| `MOB-005` | `mobility_diff_base` | Rear T-Wing E-Stop + 30A Switchable DC Breaker + Native Charge Grommet Kit | Ø40 mm NC E-Stop + 30A switchable DC breaker (OFF during charge!) + 34x24 mm rear rubber charge-port grommet for battery native IEC 3-Pin/factory charge lead + XT90 discharge lead + 10-14 AWG wire | 1 | $28.00 | $28.00 | CA$38.50 | ₹1,650 | Amazon / DigiKey / Robu.in |
| `MOB-006` | `mobility_diff_base` | 80x80x25 mm 24V Brushless Intake Cooling Fan | Front bulkhead intake cooling fan (optional) | 1 | $7.50 | $7.50 | CA$10.50 | ₹380 | Amazon / DigiKey / Robu.in |
| `MOB-009` | `mobility_diff_base` | Mobility 24V Protection, 9-36V->5V 5A Buck & Power Split Harness Kit | Wide-input 9-36V->5.0V/5A regulated buck (shields MCU from 29.2V 8S charge!) + XH-M609 12-36V LVC (21.6V cutoff) + 24V 80A JD2912 electromechanical automotive SPST-NO DC E-Stop relay w/ pre-wired 12 AWG socket + 1N5408 coil flyback diode + 1.5KE33CA 33V bus TVS + 4-Way ATO/ATC LED blade fuse split block (15A/15A/10A/5A) + 5A/2A inline logic/fan fuses + XT90/XT60/WAGO 221-615 10-18 AWG split harness | 1 | $30.00 | $30.00 | CA$41.50 | ₹2,000 | Amazon / DigiKey / Robu.in |
| `MOB-013` | `mobility_diff_base` | Front & Rear VL53L5CX 8x8 Cliff / Obstacle ToF Imager + Qwiic Cable | SmartElex/SparkFun VL53L5CX 8x8 I2C ToF (45x45 deg) + 250-300 mm Qwiic JST-SH + LPn wire (0x30/0x31 via PC4/PC5, or $3 TCA9548A 0x70 on UNO R4) | 2 | $26.95 | $53.90 | CA$73.50 | ₹1,948 | SparkFun / Robu.in / Amazon |

## Mechanical BOM

| Part ID | Module | Name | Spec | Qty | Unit (USD) | Total (USD) | Total (CAD) | Total (INR) | Sourcing |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `MOB-007` | `mobility_diff_base` | 2-Deck Diff-Drive 5.0 mm 6061-T6 Al Laser-Cut Plate Pack | 7x DXFs / 14 plates <=480x480 mm (lower & sensor decks w/ 3 aligned scissor ToF & lower/upper KW12 wire grommets + 2x 180mm ribs w/ 63-hole 20x20mm M3 rack grid & 76x136mm wire window + front/rear bulkheads w/ universal 46x32.5 mm cliff VL53L5CX cutouts + 4x caster + 4x hub_axle_clamp) | 1 | $141.00 | $141.00 | CA$195.00 | ₹8,800 | SendCutSend / Robu.in / Local Laser |
| `MOB-008` | `mobility_diff_base` | Mobility Base 2020/2040 Extrusions & Corner Gussets | 4x 180 mm 2020 corner pillars + 8x 125 mm 2040 caster risers + 8x 2020 gussets + 16x M5 bolts/T-nuts | 1 | $26.00 | $26.00 | CA$36.00 | ₹1,400 | Misumi / Amazon / Robu.in |
| `MOB-010` | `mobility_diff_base` | Ø75x26 mm Heavy-Duty Swivel Caster (H=95 mm) | 56x56 mm plate (45x45 M6 pattern) | 4 | $8.50 | $34.00 | CA$47.20 | ₹1,920 | Amazon / McMaster / Robu.in |
| `MOB-011` | `mobility_diff_base` | Compliant Rocker Suspension Hardware | 2x ISO 10243 blue die springs (Ø20x50) + 4x 608-2RS pivot bearings + 4x M8x70 bolts/nylocs/washers | 1 | $15.00 | $15.00 | CA$21.00 | ₹750 | Misumi / Amazon / Robu.in |
| `MOB-012` | `mobility_diff_base` | Diff-Drive PETG-HS Prints & Full Mobility Fastener Kit | ~705 g PETG (rocker pods + battery clamps + bumper skis + 6 modular lower-deck & rib-rack L-shelf trays + 2x Front/Rear 35-deg VL53L5CX cliff ToF mounts; opt. mob_tray_rib_shelf_universal) + 8x M6x35 hub clamp bolts + M6/M5/M4/M3/M2 hardware | 1 | $38.00 | $38.00 | CA$52.50 | ₹2,050 | Overture / Amazon / Robu.in |
