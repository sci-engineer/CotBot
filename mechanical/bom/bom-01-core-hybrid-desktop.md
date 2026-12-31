# CotBot BOM — 1. Core Hybrid Desktop (4-Tier Stack: Head + Base + SBC + DCDC + Battery)

> Minimum flagship CotBot Desktop HRI robot (no arms, 371 mm 4-tier hybrid stack, ~558 mm total): 19 mm holeless desk cover + 86 mm Battery/Switch plinth (optionally tethered rockers & fuse/diode protection only powered by 12 V SMPS, or full 4S LiFePO4 + LVC/V-I pack) + 78 mm Active-Cooled 3-Rail DCDC plinth + 90 mm SBC plinth (ALWAYS included! Optionally populated strictly w/ speakers + TPA3110 amp + Buck-Boost DC-DC, or full Edge-AI SBC cooling/Pmod ready) + 98 mm Quiet Hybrid Base + 250 mm teardrop neck_yoke + Arduino UNO Q 5" Stereo Head.

- **Target (config):** `core`
- **Options:** `head=ard`, `sbc_audio=True`, `sbc_full=False`, `battery_pack=False`, `psu_12v=True`
- **Included Modules:** `base_core` ×1, `plinth_sbc_min` ×1, `plinth_dcdc` ×1, `plinth_bat_tethered` ×1, `plinth_bottom_cover` ×1, `head_ard` ×1, `plinth_sbc_audio` ×1, `psu_12v_smps_150w` ×1

## Cost Summary

| BOM Section | Unique Parts | Total (USD) | Total (CAD) | Total (INR) |
| :--- | ---: | ---: | ---: | ---: |
| **Electronic BOM** | 35 | $579.46 | CA$801.89 | ₹45,922 |
| **Mechanical BOM** | 16 | $160.25 | CA$220.10 | ₹7,780 |
| **Grand Total** | **51** | **$739.71** | **CA$1,021.99** | **₹53,702** |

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
| `BAT-003` | `plinth_bat_tethered` | 25A Automotive Blade Fuse + 10SQ045 Diode + Inline XT60 | Main overcurrent fuse + reverse-polarity guard + service disconnect | 1 | $4.50 | $4.50 | CA$6.20 | ₹155 | Amazon / DigiKey / Robu.in |
| `BAT-004` | `plinth_bat_tethered` | XT60E-M Direct Power Input + DC-099 M8 Charge Barrel Jack | Rear XT60E-M (X=+42) direct tethered input + M8 5.5x2.1 charge jack (X=+76) | 1 | $3.25 | $3.25 | CA$4.50 | ₹145 | Amazon / Robu.in |
| `BAT-005` | `plinth_bat_tethered` | KCD4-203 3-Pos Rocker Switch (SW1: BATT/OFF/WALL) + 7.5A Charge Fuse & Jack Cap | 1x KCD4-203 ON-OFF-ON (BATT / OFF / WALL XT60 @ X=+76) + 7.5A inline blade fuse holder & silicone 5.5x2.1 jack dust cap | 1 | $4.40 | $4.40 | CA$6.00 | ₹190 | Amazon / DigiKey / Robu.in |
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
| `AUD-001` | `plinth_sbc_audio` | 52 mm (2-inch) 4-Ohm 5W-10W Neodymium Full-Range Speaker | 52 mm OD, 42.5x42.5 mm M3 ears, <=28 mm depth (symmetric X=+-46 mm) | 2 | $4.50 | $9.00 | CA$12.40 | ₹580 | Amazon / Parts Express / AliExpress / Robu.in |
| `AUD-002` | `plinth_sbc_audio` | TPA3110 2x15W 12V Class-D Stereo Amplifier Board | 39x30 mm PCB rotated 90 deg on rear-right tray_sbc_amp, 8-24V DC | 1 | $3.50 | $3.50 | CA$4.80 | ₹240 | Amazon / AliExpress / Robu.in |
| `AUD-004` | `plinth_sbc_audio` | Passive 3.5 mm Ground-Loop Isolator & Speaker Lead Kit | Optional passive ground-loop isolator + 3-pin audio lead + 20 AWG twisted L/R wire | 1 | $4.50 | $4.50 | CA$6.20 | ₹280 | Amazon / AliExpress / Robu.in |
| `PSU-002` | `psu_12v_smps_150w` | Mean Well LRS-150-12 12V 12.5A (150W) SMPS + 14 AWG XT60 Harness | 12V (adj. 10.2-13.8V) 12.5A 150W SMPS (or 12V 10A brick) + AC cord + 14 AWG XT60 pigtail | 1 | $22.00 | $22.00 | CA$30.00 | ₹1,450 | DigiKey / Mouser / Amazon / Robu.in |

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
| `BAT-009` | `plinth_bat_tethered` | Hybrid Battery Plinth 3.0 mm Laser-Cut Panels | 3x DXF (common_panel_base_grid + batt front/back; Birch/Acrylic/POM) | 1 | $6.50 | $6.50 | CA$9.00 | ₹280 | SendCutSend / Ponoko / Robu.in |
| `BAT-010` | `plinth_bat_tethered` | Hybrid Battery Plinth PETG-HS & Captive-Nut Fasteners | ~225 g PETG (cheek_86mm L/R + dc_jack_clamp + opt. clamps/tray) + DIN 934 | 1 | $7.00 | $7.00 | CA$9.60 | ₹360 | Amazon / Robu.in |
| `COV-001` | `plinth_bottom_cover` | Hybrid Bottom Cover 3.0 mm Laser-Cut Panels | 3x DXF in hybrid/dxf/panels/plinth_bottom_cover/ (100% solid holeless bottom) | 1 | $4.50 | $4.50 | CA$6.20 | ₹200 | SendCutSend / Ponoko / Robu.in |
| `COV-002` | `plinth_bottom_cover` | Bottom Cover Captive-Nut Hardware & Rubber Feet | 6x M5x20 + 10x M3x10 SHCS + DIN 934 nuts + 4x Ø12 mm silicone feet | 1 | $3.50 | $3.50 | CA$4.80 | ₹160 | Amazon / Robu.in |
| `ARD-015` | `head_ard` | ard-mod Head PETG-HS Filament Allowance | ~105 g across 7 support-free face/clip/shutter/tray .3mf files (0.00 g sup) | 1 | $2.75 | $2.75 | CA$3.80 | ₹140 | Overture / eSUN / Robu.in |
| `AUD-006` | `plinth_sbc_audio` | SBC Audio 3DP PETG-HS Enclosure/Tray + EVA Gasket & M3 Hardware | sbc_speaker_enclosure (airtight twin chambers + 8x M3 brass inserts + open 30x44.6 mm center duct) + tray_sbc_amp (~100 g PETG 0 g sup) + EVA + M3 | 1 | $4.50 | $4.50 | CA$6.20 | ₹260 | Amazon / McMaster / Robu.in |
