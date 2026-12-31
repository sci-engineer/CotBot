# CotBot BOM — 4. Low-Cost Core-Only 100% 3D-Printed ESP32-P4 Desktop (Zero Laser Cutting)

> Standalone ultra-low-cost Core-only HRI desktop robot (cotbot-mcu-core/, 314 mm tall, ZERO laser cutting, NO plinths/arms/mobility): 100% 3D-printed monolithic base_shell + 3D-printed base_top_plate + 3D-printed 19 mm holeless plinth_bottom_cover + shared 250 mm teardrop neck_yoke + ESP32-P4-NANO 4.3" single-camera head + optional 12 V 8 A (96 W) 5.5x2.1 mm barrel DC power supply.

- **Target (config):** `mcu_core`
- **Options:** `head=mcu`, `psu_12v=True`
- **Included Modules:** `base_core_3dp_mcu` ×1, `head_mcu` ×1, `psu_12v_mcu_8a` ×1

## Cost Summary

| BOM Section | Unique Parts | Total (USD) | Total (CAD) | Total (INR) |
| :--- | ---: | ---: | ---: | ---: |
| **Electronic BOM** | 26 | $324.28 | CA$449.84 | ₹23,547 |
| **Mechanical BOM** | 7 | $103.10 | CA$139.20 | ₹5,000 |
| **Grand Total** | **33** | **$427.38** | **CA$589.04** | **₹28,547** |

## Electronic BOM

| Part ID | Module | Name | Spec | Qty | Unit (USD) | Total (USD) | Total (CAD) | Total (INR) | Sourcing |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `M3D-001` | `base_core_3dp_mcu` | Waveshare Industrial USB 3.2 Gen1 Hub (2-IN 4-OUT) | 4-Port USB-HUB-4U 7-36V ESD on base_tray_hub | 1 | $28.00 | $28.00 | CA$39.00 | ₹2,025 | Waveshare / Amazon / Robu.in |
| `M3D-002` | `base_core_3dp_mcu` | Waveshare ST3215-HS Serial Bus Servo | 20 kg-cm 106 RPM (Pan ID1 + Tilt ID2) | 2 | $27.50 | $55.00 | CA$76.00 | ₹4,900 | Waveshare / Amazon / Robu.in |
| `M3D-003` | `base_core_3dp_mcu` | SmartElex / Waveshare Serial Bus Servo Driver Board | USB-C / UART serial bus driver on base_tray_driver | 1 | $8.00 | $8.00 | CA$11.00 | ₹509 | Waveshare / Amazon / Robu.in |
| `M3D-004` | `base_core_3dp_mcu` | LTC3780 14A Auto Buck-Boost Regulator | 5-32V -> 12.0V calibrated servo rail on base_tray_ltc | 1 | $17.00 | $17.00 | CA$23.80 | ₹1,428 | Amazon / Robu.in |
| `M3D-005` | `base_core_3dp_mcu` | 5V 5A Step-Down DC-DC Buck Converter | MP1584 / XL4015 logic & head 5V rail on base_tray_buck5v | 1 | $3.50 | $3.50 | CA$5.00 | ₹185 | Amazon / Robu.in |
| `M3D-006` | `base_core_3dp_mcu` | 15SQ045 15A/45V Axial Schottky Diode | Reverse-polarity guard D1 on base DC jack J1 + 1 spare | 2 | $0.60 | $1.20 | CA$1.60 | ₹50 | DigiKey / Amazon / Robu.in |
| `M3D-007` | `base_core_3dp_mcu` | USB Type-A Female Breakout Board | BOB-12700 / RS2898 for 2x 5V-blocked USB adaptors | 2 | $5.25 | $10.50 | CA$14.50 | ₹18 | SparkFun / DigiKey / Robu.in |
| `M3D-008` | `base_core_3dp_mcu` | USB Type-A 4-Pin Male DIY Solder Plug | Bare male plugs for 2x 5V-blocked USB adaptors | 2 | $1.20 | $2.40 | CA$3.20 | ₹40 | Amazon / Robu.in |
| `M3D-009` | `base_core_3dp_mcu` | 1N5822 3A/40V Axial Schottky Diode | Adaptor DC protection diodes D4 & D5 | 2 | $0.25 | $0.50 | CA$0.70 | ₹20 | DigiKey / Amazon / Robu.in |
| `M3D-010` | `base_core_3dp_mcu` | USB 3.0 Type-A M-F Extension Cable (0.5 m) | Rear external PC host input on usb_ext_clamp | 1 | $6.99 | $6.99 | CA$9.99 | ₹249 | Amazon / Flipkart |
| `M3D-011` | `base_core_3dp_mcu` | Short Flexible Internal USB Cables (0.5-0.75 m) | Silicone/TPE <=4.5 mm OD coaxial neck USB_DBG & USB_OTG leads | 2 | $4.00 | $8.00 | CA$11.00 | ₹300 | Amazon / Robu.in |
| `M3D-012` | `base_core_3dp_mcu` | DC-099 Metal M8 Panel Barrel Jack (5.5x2.1 mm 10A) | 1x base rear J1 (X=+81) + 2x USB adaptor jacks J5/J6 | 3 | $1.25 | $3.75 | CA$5.25 | ₹75 | Amazon / Robu.in |
| `M3D-013` | `base_core_3dp_mcu` | KCD4-203 6-Pin DPDT Rocker Switch (SW1) | 21.5x28.5 mm front-right master power switch on base_shell | 1 | $1.50 | $1.50 | CA$2.00 | ₹45 | Amazon / DigiKey / Robu.in |
| `M3D-014` | `base_core_3dp_mcu` | Hookup Wire + Heat-Shrink + 6.3 mm Spade Kit | 18-26 AWG silicone wire + insulated spades + jumpers | 1 | $8.00 | $8.00 | CA$11.00 | ₹350 | Amazon / Robu.in |
| `MCU-001` | `head_mcu` | Waveshare ESP32-P4-NANO-WIFI6-DB | ESP32-P4 + Wi-Fi 6 / BLE head compute board | 1 | $22.00 | $22.00 | CA$31.00 | ₹2,150 | Waveshare / Amazon / Robu.in |
| `MCU-002` | `head_mcu` | Enclosed 3W 4-Ohm 40x28 mm Cavity Speaker | Ceiling-mounted speaker clamped by speaker_bar | 1 | $2.99 | $2.99 | CA$4.50 | ₹220 | Waveshare / Amazon / Robu.in |
| `MCU-003` | `head_mcu` | 2.4/5 GHz FPC Wi-Fi Antenna | U.FL coax antenna | 1 | $2.50 | $2.50 | CA$3.50 | ₹180 | Waveshare / Robu.in |
| `MCU-004` | `head_mcu` | Waveshare 4.3-inch DSI Capacitive Touch LCD | 800x480 DSI display | 1 | $34.00 | $34.00 | CA$47.00 | ₹4,199 | Waveshare / Amazon / Robu.in |
| `MCU-005` | `head_mcu` | Arducam 5MP OV5647 VCM Autofocus CSI Camera | Onboard crystal autofocus camera | 1 | $25.00 | $25.00 | CA$35.00 | ₹1,499 | Arducam / Amazon / Robu.in |
| `MCU-006` | `head_mcu` | CSI FFC Ribbon Cable | 15P/22P 150-200 mm ribbon | 1 | $3.50 | $3.50 | CA$4.90 | ₹180 | Arducam / Robu.in |
| `MCU-007` | `head_mcu` | VL53L5CX 8x8 Multizone ToF Imager Breakout | SmartElex / SparkFun I2C ToF | 1 | $24.95 | $24.95 | CA$34.00 | ₹849 | SparkFun / Robu.in |
| `MCU-008` | `head_mcu` | HLK-LD2420 24 GHz Human Motion Radar | 20x20 mm mmWave radar module | 1 | $3.50 | $3.50 | CA$4.80 | ₹254 | Amazon / Robu.in |
| `MCU-009` | `head_mcu` | INMP441 Circular I2S MEMS Microphone | 14 mm notched chin stereo mics | 2 | $2.50 | $5.00 | CA$7.00 | ₹398 | Amazon / Robu.in |
| `MCU-010` | `head_mcu` | Adafruit BNO085 9-DOF Fused IMU Breakout | I2C/UART 9-DOF IMU on shared head_floor_tray_imu | 1 | $29.00 | $29.00 | CA$40.00 | ₹2,399 | Adafruit / DigiKey / Robu.in |
| `MCU-011` | `head_mcu` | TXS0102 2-Ch Bidirectional Level Shifter | 3.3V-5V 1 Mbps servo UART | 1 | $1.50 | $1.50 | CA$2.10 | ₹75 | Amazon / DigiKey / Robu.in |
| `PSU-003` | `psu_12v_mcu_8a` | 12V 8A (96W) Desktop AC-DC Power Adapter (5.5x2.1 mm Barrel) | UL/CE-listed 12V 6A-8A (e.g. Mean Well GST90A12 6.67A or 12V 8A brick) w/ 5.5x2.1 mm center-positive plug | 1 | $16.00 | $16.00 | CA$22.00 | ₹950 | DigiKey / Amazon / Robu.in |

## Mechanical BOM

| Part ID | Module | Name | Spec | Qty | Unit (USD) | Total (USD) | Total (CAD) | Total (INR) | Sourcing |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `M3D-015` | `base_core_3dp_mcu` | 6808-2RS Thin-Section Ball Bearing | 40x52x7 mm rubber-sealed (2 Pan + 2 Tilt) | 4 | $5.00 | $20.00 | CA$28.00 | ₹800 | Amazon / VXB / IndiaMART |
| `M3D-016` | `base_core_3dp_mcu` | M3 Brass Heat-Set Insert Pack (180-200 pcs) | M3x4..6x5.0 mm OD GENERIC pack for monolithic 3DP base + head | 1 | $10.00 | $10.00 | CA$13.50 | ₹550 | CNC Kitchen / Amazon / Robu.in |
| `M3D-017` | `base_core_3dp_mcu` | M2 Brass Heat-Set Insert Pack (50 pcs) | M2x3..4x3.5 mm OD GENERIC pack for trays & clips | 1 | $7.00 | $7.00 | CA$9.50 | ₹400 | CNC Kitchen / Amazon / Robu.in |
| `M3D-018` | `base_core_3dp_mcu` | Monolithic 3DP Core M5/M3/M2 Fastener Captive-Nut & Magnet Kit | DIN 912/7991 M5x20 + DIN 934 M5/M3/M2 nuts + DIN 125 washers + M3/M2 + N52 magnets | 1 | $19.00 | $19.00 | CA$26.00 | ₹900 | Amazon / McMaster / Robu.in |
| `M3D-019` | `base_core_3dp_mcu` | Self-Adhesive Rubber Feet (12 mm diameter) | Fits holeless 3D-printed 19 mm plinth_bottom_cover | 4 | $0.15 | $0.60 | CA$0.80 | ₹20 | Amazon / Robu.in |
| `M3D-020` | `base_core_3dp_mcu` | PETG-HS 1.75 mm Filament Spool (100% 3DP Base + Yoke + Head) | 2x 1 kg spools (monolithic base_shell + base_top_plate + plinth_bottom_cover + yoke + head) | 2 | $22.00 | $44.00 | CA$58.00 | ₹2,200 | Overture / eSUN / Robu.in |
| `MCU-012` | `head_mcu` | mcu-mod Head PETG-HS Filament Allowance | ~106 g across face/clip/shutter/tray .3mf files (0.00 g sup) | 1 | $2.50 | $2.50 | CA$3.40 | ₹130 | Overture / eSUN / Robu.in |
