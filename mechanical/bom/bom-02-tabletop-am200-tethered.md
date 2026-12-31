# CotBot BOM — 2. Single-Plate Tabletop AM-ARM200 (Unified 5-Tier Torso — Opt. Batteries & SBC)

> Precision tabletop manipulation platform on ONE monolithic 600x330x5 mm 6061-T6 Al calibration plate (+-0.1 mm known head-to-arm transforms) carrying the EXACT SAME 5-tier hybrid torso shells as Mobile (plinth_mobility + 2x 86 mm Battery/Switch plinths + Active-Cooled DCDC + 90 mm SBC plinth + Quiet Base + Arduino UNO Q 5" Stereo Head) and the EXACT SAME +210 mm bolted 2020 arm towers (100% zero-waste Tabletop -> Mobile upgrade!). On Tabletop, BOTH the 2x 4S LiFePO4 battery packs/circuits AND the SBC cooling/Pmods are OPTIONAL — run tethered from a 12 V 29 A (350 W) Mean Well LRS-350-12 SMPS into the rear XT60E-M inlets or go cordless anytime!

- **Target (config):** `tabletop_am200`
- **Options:** `head=ard`, `arms=dual`, `sbc_audio=True`, `sbc_full=False`, `battery_pack=False`, `psu_12v=True`
- **Included Modules:** `base_core` ×1, `plinth_sbc_min` ×1, `plinth_dcdc` ×1, `plinth_bat_tethered` ×2, `plinth_mobility` ×1, `arm_towers_mobile` ×1, `tabletop_am200_rig` ×1, `head_ard` ×1, `arm_am200_single` ×2, `plinth_sbc_audio` ×1, `psu_12v_smps_350w` ×1

## Cost Summary

| BOM Section | Unique Parts | Total (USD) | Total (CAD) | Total (INR) |
| :--- | ---: | ---: | ---: | ---: |
| **Electronic BOM** | 38 | $1,115.61 | CA$1,544.59 | ₹91,512 |
| **Mechanical BOM** | 21 | $409.25 | CA$563.40 | ₹22,070 |
| **Grand Total** | **59** | **$1,524.86** | **CA$2,107.99** | **₹113,582** |

## Electronic BOM

| Part ID | Module | Name | Spec | Qty | Unit (USD) | Total (USD) | Total (CAD) | Total (INR) | Sourcing |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `COM-001` | `base_core` | Waveshare Industrial USB 3.2 Gen1 Hub | Dual-Host 4-Port USB-HUB-4U 7-36V ESD (IN1: UNO Q / IN2: Rear Ext) | 1 | $28.00 | $28.00 | CA$39.00 | ₹2,025 | Waveshare / Amazon / Robu.in |
| `COM-002` | `base_core` | Waveshare ST3215-HS Serial Bus Servo | 20 kg-cm 106 RPM (Pan ID1 + Tilt ID2) | 2 | $27.50 | $55.00 | CA$76.00 | ₹4,900 | Waveshare / Amazon / Robu.in |
| `COM-003` | `base_core` | Waveshare ESP32-P4-Core-DEV-KIT | 58x28.62 mm ESP32-P4NRW32X (32MB PSRAM+Flash; 4x UART + I2C + CAN + I2S) | 1 | $11.00 | $11.00 | CA$15.50 | ₹950 | Waveshare / Amazon / Robu.in |
| `COM-004` | `base_core` | Base Perfboard & 74AHCT126 3-Bus Servo Interface Kit | 70x50 mm FR-4 perfboard + 74AHCT126 DIP + 1.8k/3.3k RX dividers + 2x20 headers | 1 | $5.00 | $5.00 | CA$7.00 | ₹320 | DigiKey / Amazon / Robu.in |
| `COM-005` | `base_core` | INMP441 Circular I2S MEMS Microphone | 14 mm notched stereo pair (112 mm baseline X=+-56 on base_front_sensor_bar) | 2 | $2.50 | $5.00 | CA$7.00 | ₹398 | Amazon / Robu.in |
| `COM-006` | `base_core` | HLK-LD2420 24 GHz Human Presence Radar | Compact UART radar dead-centered behind solid front panel (optional DIY) | 1 | $4.50 | $4.50 | CA$6.20 | ₹350 | AliExpress / Amazon / Robu.in |
| `COM-007` | `base_core` | Compact USB 3.0 to Gigabit Ethernet Dongle + D-Series RJ45 | <=56x24x15 mm USB3-GbE on tray_base_eth + rear panel RJ45 bulkhead | 1 | $13.00 | $13.00 | CA$18.00 | ₹899 | Amazon / DigiKey / Robu.in |
| `COM-008` | `base_core` | USB 3.0 Type-A M-F Extension Cable | 0.5 m rear panel host-override input (Hub IN2 on tray_base_usb_clamp) | 1 | $6.99 | $6.99 | CA$9.99 | ₹249 | Amazon / Flipkart |
| `COM-009` | `base_core` | 4-Pin Molex Mini-Fit Jr. Panel-Mount Signal Set | 2x rear housings + mating plugs + pins on 1.8 mm-web base_molex_bezel | 1 | $4.00 | $4.00 | CA$5.50 | ₹240 | DigiKey / Mouser / Robu.in |
| `COM-010` | `base_core` | Short Flexible Internal USB Cables | 0.5-0.75 m silicone/TPE <=4.5 mm OD coaxial neck + internal USB loom | 2 | $4.00 | $8.00 | CA$11.00 | ₹300 | Amazon / Robu.in |
| `COM-011` | `base_core` | Hookup Wire and Crimp Terminal Kit | 14-26 AWG silicone wire + heat-shrink + JST/Molex crimps | 1 | $8.00 | $8.00 | CA$11.00 | ₹350 | Amazon / Robu.in |
| `SBC-001` | `plinth_sbc_min` | SBC Plinth Buck-Boost / USB-C PD Power Converter | 40.5x68x24 mm on right-corridor tray_sbc_dcdc (5V/12V/19V aux or user SBC) | 1 | $12.00 | $12.00 | CA$16.50 | ₹950 | Amazon / Pololu / Robu.in |
| `DCD-001` | `plinth_dcdc` | LTC3780 14A Auto Buck-Boost Regulator | 5-32V -> 12.00V calibrated (3x 90-deg parallel airflow: L-Arm / Core-SBC / R-Arm) | 3 | $17.00 | $51.00 | CA$71.40 | ₹4,284 | Amazon / Robu.in |
| `DCD-002` | `plinth_dcdc` | 5V 5A Step-Down DC-DC Buck Converter | MP1584 / XL4015 clean 5V logic & USB hub rail | 1 | $3.50 | $3.50 | CA$5.00 | ₹185 | Amazon / Robu.in |
| `DCD-003` | `plinth_dcdc` | 60x60x15 mm 4-Pin PWM Axial Intake Fan | 12V front-to-rear active cooling across 3x LTC3780 heatsinks (X=+-45 mm) | 2 | $5.50 | $11.00 | CA$15.00 | ₹640 | Amazon / DigiKey / Robu.in |
| `DCD-004` | `plinth_dcdc` | Adafruit EMC2101 I2C PWM Fan Controller + Splitter | PID 4808 25 kHz PWM + temp sensing + dual 4-pin PWM splitter | 1 | $8.50 | $8.50 | CA$11.80 | ₹699 | Adafruit / DigiKey / Robu.in |
| `DCD-005` | `plinth_dcdc` | XT60E-M Panel-Mount 12V Arm Power Output Set | 2x rear panel XT60E-M (X=+-68 mm) + mating plugs + 12-14 AWG wire | 1 | $6.00 | $6.00 | CA$8.20 | ₹380 | Amazon / DigiKey / Robu.in |
| `BAT-003` | `plinth_bat_tethered` | 25A Automotive Blade Fuse + 10SQ045 Diode + Inline XT60 | Main overcurrent fuse + reverse-polarity guard + service disconnect | 2 | $4.50 | $9.00 | CA$12.40 | ₹310 | Amazon / DigiKey / Robu.in |
| `BAT-004` | `plinth_bat_tethered` | XT60E-M Direct Power Input + DC-099 M8 Charge Barrel Jack | Rear XT60E-M (X=+42) direct tethered input + M8 5.5x2.1 charge jack (X=+76) | 2 | $3.25 | $6.50 | CA$9.00 | ₹290 | Amazon / Robu.in |
| `BAT-005` | `plinth_bat_tethered` | KCD4-203 3-Pos Rocker Switch (SW1: BATT/OFF/WALL) + 7.5A Charge Fuse & Jack Cap | 1x KCD4-203 ON-OFF-ON (BATT / OFF / WALL XT60 @ X=+76) + 7.5A inline blade fuse holder & silicone 5.5x2.1 jack dust cap | 2 | $4.40 | $8.80 | CA$12.00 | ₹380 | Amazon / DigiKey / Robu.in |
| `ARD-001` | `head_ard` | Arduino UNO Q (4 GB) | Qualcomm QRB2210 Debian Linux + STM32U585 RT MCU | 1 | $59.00 | $59.00 | CA$82.00 | ₹5,499 | Arduino / DigiKey / Robu.in |
| `ARD-002` | `head_ard` | Arduino UNO Media Carrier | ASX00083 (DSI0 + dual CSI0/CSI1 + 3.5 mm stereo audio out; no Breakout Carrier) | 1 | $25.00 | $25.00 | CA$35.00 | ₹2,350 | Arduino / DigiKey / Robu.in |
| `ARD-004` | `head_ard` | Waveshare 5-DSI-TOUCH-A 5.0-inch Touch LCD | 720x1280 IPS capacitive DSI display | 1 | $54.99 | $54.99 | CA$76.00 | ₹5,699 | Waveshare / Amazon / Robu.in |
| `ARD-005` | `head_ard` | IMX219 8MP MIPI-CSI Camera Module | Matched 72 mm symmetric stereo baseline pair (X=+-36 mm) | 2 | $24.99 | $49.98 | CA$69.00 | ₹4,398 | Arducam / Waveshare / Robu.in |
| `ARD-006` | `head_ard` | 22-Pin 0.5 mm CSI FFC Ribbon Cables | 150 mm stereo camera ribbon pair | 2 | $2.50 | $5.00 | CA$7.00 | ₹240 | Arducam / Robu.in |
| `ARD-007` | `head_ard` | Ultra-Quiet 40x40x10 mm 5V 4-Pin PWM Ceiling Fan | Noctua NF-A4x10 5V PWM (or 4020 5V PWM; 123-140 mm from floor IMU) | 2 | $14.95 | $29.90 | CA$41.00 | ₹2,700 | Noctua / Amazon / DigiKey |
| `ARD-008` | `head_ard` | Shielded 3.5 mm Stereo Speaker Line-Out Cable | 0.75 m thin Ø3.2 mm shielded TRS line-out down Ø22.4 mm neck bore | 1 | $2.50 | $2.50 | CA$3.50 | ₹150 | Amazon / Robu.in |
| `ARD-009` | `head_ard` | CAN-FD Transceiver Module | MCP2562FD / TJA1051T up to 5 Mbps (FDCAN1) | 1 | $4.50 | $4.50 | CA$6.20 | ₹299 | Waveshare / DigiKey / Robu.in |
| `ARD-011` | `head_ard` | VL53L5CX 8x8 Multizone ToF Imager Breakout | SmartElex / SparkFun I2C ToF dead-centered at X=0 | 1 | $24.95 | $24.95 | CA$34.00 | ₹849 | SparkFun / Robu.in |
| `ARD-013` | `head_ard` | Adafruit BNO085 / BNO086 9-DOF Fused IMU Breakout | I2C/UART 9-DOF IMU on shared head_floor_tray_imu | 1 | $29.00 | $29.00 | CA$40.00 | ₹2,399 | Adafruit / DigiKey / Robu.in |
| `ARD-014` | `head_ard` | Qwiic / JST-SH 4-Pin Cables | 100-150 mm UNO Q -> IMU -> ToF daisy chain | 2 | $1.50 | $3.00 | CA$4.00 | ₹180 | SparkFun / Adafruit / Robu.in |
| `AM2-001` | `arm_am200_single` | Feetech STS3095 High-Torque Bus Servo | 95 kg-cm (9.32 N-m) 12V (J1 Pan + J2 Shoulder + J3 Elbow) | 6 | $52.00 | $312.00 | CA$432.00 | ₹27,000 | Feetech / AliExpress / Robu.in |
| `AM2-002` | `arm_am200_single` | Feetech STS3215 Serial Bus Servo | 30 kg-cm (2.94 N-m) 12V (J4 Flex + J5 Yaw + J6 Roll + J7 Gripper) | 8 | $22.00 | $176.00 | CA$244.00 | ₹15,600 | Feetech / Waveshare / Robu.in |
| `AM2-003` | `arm_am200_single` | AM-ARM200 Power & Signal Harness (Parallel J1-J3 Trunk) | 0.8 m 14 AWG XT60 power (plinth_dcdc) + 4-pin Molex signal (base ESP32-P4) + 1000 uF/25V cap + parallel 18/16 AWG J1-J3 power taps (stock 22 AWG daisy chain J4-J7 + DATA) | 2 | $12.00 | $24.00 | CA$33.00 | ₹1,300 | Amazon / Robu.in |
| `AUD-001` | `plinth_sbc_audio` | 52 mm (2-inch) 4-Ohm 5W-10W Neodymium Full-Range Speaker | 52 mm OD, 42.5x42.5 mm M3 ears, <=28 mm depth (symmetric X=+-46 mm) | 2 | $4.50 | $9.00 | CA$12.40 | ₹580 | Amazon / Parts Express / AliExpress / Robu.in |
| `AUD-002` | `plinth_sbc_audio` | TPA3110 2x15W 12V Class-D Stereo Amplifier Board | 39x30 mm PCB rotated 90 deg on rear-right tray_sbc_amp, 8-24V DC | 1 | $3.50 | $3.50 | CA$4.80 | ₹240 | Amazon / AliExpress / Robu.in |
| `AUD-004` | `plinth_sbc_audio` | Passive 3.5 mm Ground-Loop Isolator & Speaker Lead Kit | Optional passive ground-loop isolator + 3-pin audio lead + 20 AWG twisted L/R wire | 1 | $4.50 | $4.50 | CA$6.20 | ₹280 | Amazon / AliExpress / Robu.in |
| `PSU-001` | `psu_12v_smps_350w` | Mean Well LRS-350-12 12V 29A (350W) SMPS + Dual 12 AWG XT60 Harness | 12V (adj. 10.2-13.8V) 29A 350W enclosed SMPS (3x V+/V- pairs) + AC cord + 2x 12 AWG XT60 pigtails | 1 | $34.00 | $34.00 | CA$47.00 | ₹2,650 | DigiKey / Mouser / Amazon / Robu.in |

## Mechanical BOM

| Part ID | Module | Name | Spec | Qty | Unit (USD) | Total (USD) | Total (CAD) | Total (INR) | Sourcing |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `COM-015` | `base_core` | 6808-2RS Thin-Section Ball Bearing | 40x52x7 mm rubber-sealed (2 Pan + 2 Tilt) | 4 | $5.00 | $20.00 | CA$28.00 | ₹800 | Amazon / VXB / IndiaMART |
| `COM-016` | `base_core` | Hybrid Core Base 3.0 mm Laser-Cut Panels | 5x DXF (2x top + common_panel_base_grid + base front/back; Birch/Acrylic/POM) | 1 | $12.00 | $12.00 | CA$16.50 | ₹550 | SendCutSend / Ponoko / Robu.in |
| `COM-018` | `base_core` | M3 Brass Heat-Set Insert Pack | M3x5 & short M3x4x5.0 mm OD GENERIC (100-pack) | 1 | $8.00 | $8.00 | CA$11.00 | ₹420 | CNC Kitchen / Amazon / Robu.in |
| `COM-019` | `base_core` | M2 Brass Heat-Set Insert Pack | M2x4x3.5 mm OD GENERIC (50-pack) | 1 | $6.50 | $6.50 | CA$9.00 | ₹360 | CNC Kitchen / Amazon / Robu.in |
| `COM-020` | `base_core` | Core Hybrid M5/M3/M2 Fastener Captive-Nut & Magnet Kit | DIN 934 M5/M3/M2 hex nuts + M5x20/M3/M2 SHCS/CSK (incl. M2x12) + 8x Ø5x2 N52 magnets | 1 | $16.00 | $16.00 | CA$22.00 | ₹750 | Amazon / McMaster / Robu.in |
| `COM-022` | `base_core` | PETG-HS 1.75 mm Filament Spool | 1 kg spools (Core Base + Yoke + head_rear + trays; only 2.55 g supports) | 2 | $20.00 | $40.00 | CA$54.00 | ₹2,100 | Overture / eSUN / Robu.in |
| `SBC-004` | `plinth_sbc_min` | Hybrid SBC Plinth 3.0 mm Laser-Cut Panels | 3x DXF (common_panel_base_grid + sbc front w/ dual 52mm grilles & center duct + sbc back) | 1 | $6.50 | $6.50 | CA$9.00 | ₹280 | SendCutSend / Ponoko / Robu.in |
| `SBC-005` | `plinth_sbc_min` | Hybrid SBC Plinth PETG-HS & Captive-Nut Fasteners | ~270 g PETG (cheek_90mm L/R + tray_sbc_dcdc + plinth_io_plate + opt. SBC adapter/tray) + DIN 934 | 1 | $8.00 | $8.00 | CA$11.00 | ₹420 | Amazon / Robu.in |
| `DCD-006` | `plinth_dcdc` | Hybrid DCDC Plinth 3.0 mm Laser-Cut Panels | 3x DXF (common_panel_base_grid + dcdc front/back; Birch/Acrylic/POM) | 1 | $6.50 | $6.50 | CA$9.00 | ₹280 | SendCutSend / Ponoko / Robu.in |
| `DCD-007` | `plinth_dcdc` | Hybrid DCDC Plinth PETG-HS & Captive-Nut Fasteners | ~230 g PETG (cheek_78mm L/R + 5 grid trays; 0.00 g sup) + DIN 934 M5/M3 + fan bolts | 1 | $8.00 | $8.00 | CA$11.00 | ₹420 | Amazon / Robu.in |
| `BAT-009` | `plinth_bat_tethered` | Hybrid Battery Plinth 3.0 mm Laser-Cut Panels | 3x DXF (common_panel_base_grid + batt front/back; Birch/Acrylic/POM) | 2 | $6.50 | $13.00 | CA$18.00 | ₹560 | SendCutSend / Ponoko / Robu.in |
| `BAT-010` | `plinth_bat_tethered` | Hybrid Battery Plinth PETG-HS & Captive-Nut Fasteners | ~225 g PETG (cheek_86mm L/R + dc_jack_clamp + opt. clamps/tray) + DIN 934 | 2 | $7.00 | $14.00 | CA$19.20 | ₹720 | Amazon / Robu.in |
| `PLM-001` | `plinth_mobility` | plinth_mobility 3DP PETG-HS Structural Adapter | 240x247x44 mm (438.5 g Profile D PETG-HS; 0.00 g supports) | 1 | $11.00 | $11.00 | CA$15.00 | ₹580 | Overture / eSUN / Robu.in |
| `PLM-002` | `plinth_mobility` | plinth_mobility Mounting Fastener Kit | 12x M6x20 SHCS/nylocs/washers (base) + 8x M5x20 SHCS/DIN 934 nuts (top) | 1 | $6.50 | $6.50 | CA$9.00 | ₹300 | Amazon / McMaster / Robu.in |
| `ATW-001` | `arm_towers_mobile` | Mobile +210 mm Arm Wings + Shear Webs + Tie-Bar (5 mm Al) | 2x arm_wing_plate_mobile + 6x 210 mm webs + arm_portal_rear_tie_bar | 1 | $68.00 | $68.00 | CA$94.00 | ₹4,200 | SendCutSend / Robu.in / Local Laser |
| `ATW-002` | `arm_towers_mobile` | Mobile +210 mm 2020 Arm Tower Extrusions Bolts & PETG Collars | 8x 205 mm 2020 extrusions + 16x M5x16 SHCS + 4x arm_riser_collar (378 g PETG) | 1 | $36.00 | $36.00 | CA$49.50 | ₹1,950 | Misumi / Amazon / Robu.in |
| `TTR-001` | `tabletop_am200_rig` | Single Calibration Plate (600x330x5.0 mm 6061-T6 Al) | tabletop_am200_baseplate_600x330.dxf (zero splice seams) | 1 | $68.00 | $68.00 | CA$94.00 | ₹4,200 | SendCutSend / Robu.in / Local Laser |
| `TTR-002` | `tabletop_am200_rig` | Tabletop Non-Slip Rubber Feet & M4 Hardware | 6x Ø28x18 mm heavy-duty rubber feet + M4x12 SHCS & locknuts | 1 | $6.00 | $6.00 | CA$8.20 | ₹280 | Amazon / McMaster / Robu.in |
| `ARD-015` | `head_ard` | ard-mod Head PETG-HS Filament Allowance | ~105 g across 7 support-free face/clip/shutter/tray .3mf files (0.00 g sup) | 1 | $2.75 | $2.75 | CA$3.80 | ₹140 | Overture / eSUN / Robu.in |
| `AM2-004` | `arm_am200_single` | AM-ARM200 PETG-HS Links & Fastener Kit | ~660 g PETG-HS (8 .3mf links w/ SLIM30-ULTRA sup) + M5/M3/M2 SHCS | 2 | $24.00 | $48.00 | CA$66.00 | ₹2,500 | Overture / eSUN / Robu.in |
| `AUD-006` | `plinth_sbc_audio` | SBC Audio 3DP PETG-HS Enclosure/Tray + EVA Gasket & M3 Hardware | sbc_speaker_enclosure (airtight twin chambers + 8x M3 brass inserts + open 30x44.6 mm center duct) + tray_sbc_amp (~100 g PETG 0 g sup) + EVA + M3 | 1 | $4.50 | $4.50 | CA$6.20 | ₹260 | Amazon / McMaster / Robu.in |
