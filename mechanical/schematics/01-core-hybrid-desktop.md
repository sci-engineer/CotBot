# Schematic 01 — Core Hybrid Desktop (`core`, 4-Tier `ard-mod`)

**Applies to:** Config 1 (`core`) — `19 mm plinth_bottom_cover` + `86 mm plinth_bat` (tethered `Mean Well LRS-150-12` `12 V` SMPS or optional `4S LiFePO4` pack) + `78 mm plinth_dcdc` + `90 mm plinth_sbc` (minimal stereo audio + Buck-Boost, or full Edge-AI SBC) + `98 mm base` + `250 mm neck_yoke` + `ard_head` (`Arduino UNO Q + Media Carrier`).

---

## 1. System Power & Signal Architecture Graph

```mermaid
flowchart TB
    subgraph BATT["Tier 1 — batt (86 mm · ONLY Tier w/ 1x Front Rocker SW1)"]
        PSU["Rear XT60E-M (X=+42)\n12V 12.5A SMPS (LRS-150-12)\nOR Direct Wall Supply"]
        CHG["Rear DC-099 M8 (X=+76)\n4S 14.6V <=5A Charger (Opt.)\n+ 7.5A Inline Fuse & Dust Cap"]
        PACK["Optional 4S 18-24Ah 3C LiFePO4\n+ Separate-Port BMS (Omit if Tethered)"]
        FUSE["25A Blade Fuse\n+ 10SQ045 Diode"]
        LVC["Optional Cordless:\nLVC + 40-60A MOSFET Pilot\n+ INA226 (I2C 0x40)"]
        SW1["Front SW1 (KCD4-203, X=+76)\nBATT / OFF / WALL XT60\n(Cold Break-Before-Make Selector)"]
        PSU --> FUSE --> SW1
        PACK --> LVC --> SW1
        CHG --> PACK
    end

    subgraph DCDC["Tier 2 — dcdc (78 mm · Active-Cooled Power, ZERO Rockers)"]
        LTC2["LTC3780 #2 (12.00V / 10-14A)\nBase + Neck + Audio + SBC 12V"]
        LTC13["LTC3780 #1 & #3 (12.00V / 14A)\nArm-Ready Rear XT60E-M L/R"]
        B5V["5V 5A Step-Down Buck\nHub + ESP32-P4 + 74AHCT126"]
        EMC["EMC2101 I2C PWM (0x4C)\n-> 2x 60x60x15 mm Front Intake Fans"]
    end

    subgraph SBC["Tier 3 — sbc (90 mm · Always Included, ZERO Rockers)"]
        SBCDC["Right-Corridor Buck-Boost DC-DC\n(5V/12V/19V Aux or User SBC)"]
        AMP["TPA3110 12V Stereo Amp (90-deg)\n-> 2x 52 mm 4-Ohm Speakers"]
        USBC["Optional Edge-AI SBC\n(RPi 5 / Orin / VENTUNO Q)\n+ Rear 4010 Fan + 2x Pmod"]
    end

    subgraph BASE["Tier 4 — base (98 mm · Quiet Zone: ZERO Rockers/Fans/Speakers)"]
        HUB["Waveshare Dual-Host USB 3.2 Hub\nIN1: UNO Q Head | IN2: Rear Ext USB3-A"]
        P4["Waveshare ESP32-P4-Core-DEV-KIT\n70x50 Perfboard + 74AHCT126 + RX Dividers"]
        NECK_SRV["Pan (ID1) & Tilt (ID2)\nST3215-HS 12V Bus Servos"]
        MICS["Front 10 mm Sensor Bar:\n2x INMP441 I2S Stereo Mics (X=+-56)\n+ Centered HLK-LD2420 Radar"]
        ETH["USB3-GbE Dongle -> Rear RJ45"]
        MOLEX["2x Rear 4-Pin Molex Mini-Fit Jr.\n(Molex A: Arm Buses | Molex B: CAN-FD)"]
    end

    subgraph HEAD["ard_head (140 x 96 x 150 mm · Media Carrier ONLY)"]
        UNOQ["Arduino UNO Q (QRB2210 + STM32U585)\n+ Media Carrier ASX00083"]
        OPTICS["Waveshare 5-DSI-TOUCH-A (5 in)\n+ 2x IMX219 Stereo (72 mm)\n+ Centered VL53L5CX ToF (0x29)"]
        HIMU["Floor BNO085/BNO086 IMU (0x4A)\n+ 2x Quiet 4010/4020 5V PWM Fans"]
        HCAN["MCP2562FD / TJA1051T CAN-FD"]
    end

    SW1 ==>|"12-14 AWG via (0,+72) Trunk"| LTC2
    SW1 ==> LTC13
    SW1 ==> B5V
    LTC2 ==>|"12.00V"| NECK_SRV
    LTC2 ==>|"12.00V"| AMP
    LTC2 ==>|"12.00V"| SBCDC
    LTC2 ==>|"12.00V"| EMC
    SW1 ==>|"BATT_PWR 18 AWG\nvia Ø22.4 Neck Bore"| UNOQ
    B5V ==>|"5.0V"| HUB
    B5V ==>|"5.0V"| P4
    B5V ==>|"5.0V"| HIMU
    HUB <-->|"USB-C->A via Neck Bore\n(Verify 0 VBUS Backfeed)"| UNOQ
    HUB <--> P4
    HUB <--> ETH
    HUB -.->|"Optional USB3"| USBC
    P4 <-->|"UART1 1Mbps via 74AHCT126"| NECK_SRV
    P4 <-->|"UART2/3"| MOLEX
    P4 <-->|"I2S0 3.3V"| MICS
    P4 <-->|"UART4 3.3V"| MICS
    P4 <-->|"I2C0 3.3V"| EMC
    P4 <-->|"I2C0 3.3V"| LVC
    HCAN <-->|"CAN_H / CAN_L via Neck Bore"| P4
    HCAN <--> MOLEX
    UNOQ -.->|"Shielded 3.5 mm TRS Line-Out\nvia Ø22.4 Neck & (0,+72) Trunk"| AMP
    UNOQ <--> OPTICS
    UNOQ <--> HIMU
    UNOQ <--> HCAN
```

---

## 2. Critical Signal & Bus Pinout Tables

### 2.1 `ESP32-P4-Core-DEV-KIT` + `74AHCT126` 3-Bus Half-Duplex Servo Interface (`base`)

The `70 × 50 mm` perfboard on `tray_base_ctrl` eliminates three discrete Feetech/Waveshare Servo Driver boards using **one `74AHCT126` DIP-14 quad tri-state buffer** (`VCC = +5.0 V`, `100 nF` decoupling cap across pins `14–7`):

| Servo Bus | Target | `74AHCT126` Gate | Input (`A` ← P4 TX) | Enable (`OE` ← P4 RTS + `10 kΩ` PD) | Output (`Y` → `100 Ω` → `DATA`) | RX Return (`DATA` → `1.8 kΩ / 3.3 kΩ` → P4 RX) |
|---|---|---|---|---|---|---|
| **Bus #1** | Neck Pan (`ID 1`) + Tilt (`ID 2`) `ST3215-HS` | Gate 1 (`1A/1OE/1Y`) | `UART1_TX` | `UART1_RTS` (active-HIGH) | `NECK_DATA` (`10 kΩ` PU to `+5 V`) | `UART1_RX` (`3.24 V` peak, `< 30 ns` rise) |
| **Bus #2** | Left Arm (`AM-ARM200` / `SO-101`) | Gate 2 (`2A/2OE/2Y`) | `UART2_TX` | `UART2_RTS` (active-HIGH) | `ARM_L_DATA` → Rear Molex A Pin 1 | `UART2_RX` |
| **Bus #3** | Right Arm (`AM-ARM200` / `SO-101`) | Gate 3 (`3A/3OE/3Y`) | `UART3_TX` | `UART3_RTS` (active-HIGH) | `ARM_R_DATA` → Rear Molex A Pin 3 | `UART3_RX` |

> **Peripherals on `ESP32-P4-Core`:** `UART4` → `HLK-LD2420` (`3.3 V`, `115200`/`256000` baud); `I2S0` (`SCK`, `WS`, `SD`) → `2 × INMP441` (`L/R = GND` Left `X = -56`, `L/R = 3.3 V` Right `X = +56`); `I2C0` → `EMC2101` (`0x4C`) + `INA226` (`0x40`/`0x41`); `TWAI` → `CAN-FD` bus.

### 2.2 Rear Base Connector Pinouts (`base/panel_back.dxf`)

| Connector | Location | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
|---|---|---|---|---|---|
| **Molex A (`4-Pin Mini-Fit Jr.`)** | `X = +50.0, Z = 34.0` | `ARM_L_DATA` (`5 V` half-duplex) | `GND` | `ARM_R_DATA` (`5 V` half-duplex) | `GND` |
| **Molex B (`4-Pin Mini-Fit Jr.`)** | `X = +70.0, Z = 34.0` | `CAN_H` | `CAN_L` | `GND` | `I2C_SDA / AUX` |
| **D-Series RJ45** | `X = -66.0, Z = 44.0` | Direct Cat6 pass-through from `tray_base_eth` USB3-GbE dongle | — | — | — |
| **USB 3.0 Type-A Female** | `X = -42.0, Z = 17.4` | External PC host override into Waveshare Hub `IN2` | — | — | — |

### 2.3 Coaxial Neck Bore (`Ø22.4 mm`) Cable Loom Budget (`9.0%` Fill)

1. **`BATT_PWR` (`10.0–14.6 V`):** Twisted `18 AWG` silicone pair → `Arduino UNO Q VIN` (`7–24 V` rated).
2. **`USB-C → USB-A` Host Lead:** Ultra-flexible TPE/silicone `≤ Ø4.5 mm` → Waveshare Hub `IN1`.
3. **Shielded Stereo Audio Line-Out:** Thin `Ø3.2 mm` TRS cable from Media Carrier `3.5 mm` jack → `sbc` `TPA3110` input *(add inline ground-loop isolator if needed)*.
4. **`CAN-FD` Twisted Pair:** `24 AWG` twisted (`CAN_H`, `CAN_L`) between head transceiver and base/rear Molex B.
5. **Head Ceiling Fans (`2 × Noctua NF-A4x10/A4x20 5V PWM` — No Separate Head Fan Controller):** Both 4-pin fans have built-in PWM switching. Wire `+5 V` & `GND` directly to `Arduino UNO Q`'s `5 V` rail (`~50 mA` each, `~100 mA` total) and tie both Blue `PWM` pins to one `STM32U585` `25 kHz` PWM GPIO (`30–50%` duty = `< 10–12 dBA`; optional Green `TACH` to an `INPUT_PULLUP` pin). Leaving `PWM` disconnected safely defaults to `100%` speed (`~19.6 dBA`) as a zero-code fallback. Twist `5 V / GND / PWM / TACH` tightly and route down the **LEFT (`-X`, `X = -48 mm`) cable-tie lane** (`> 75 mm` from floor `BNO085` IMU). *(The `EMC2101` I2C fan controller is strictly in `plinth_dcdc` for the two `6015` `12 V` intake fans.)*

### 2.4 Optional `4S` Battery Plinth (`86 mm`) Orientation, Charging Harness & LVC Notes

- **Pack Orientation & `+X` Side Wire Exit:** Bay fits **`≤ 174 × 114 × 76 mm`** (`78.9 mm` floor-to-rim). For `4S3P` `32650` `18 Ah` packs (`~145 × 105–110 × 75 mm`), orient the **`≤ 76 mm` axis vertically (`Z`)** and point the **`XT60` & DC/JST-XH leads toward `+X` (right)** (`29–38 mm` open room beside `tray_batt_ctrl`, single front `SW1`, and rear ports — **never route thick `12 AWG` cables over the top face!**). Use thin `~1.5–2.0 mm` Velcro straps and low-profile/button-head `M3` screws on the floor of the tier directly above.
- **Single-Rocker `SW1` (`BATT — OFF — WALL`) & Direct Fused Barrel Charge Port:** Front **`SW1`** (`KCD4-203` `ON-OFF-ON` at `X = +76`) is a **cold break-before-make selector** (`BATT` = cordless pack, center **`OFF`** = 100% power cut, `WALL` = rear `XT60E-M`). Switching between `BATT` and `WALL` causes a brief power drop (power-cycle) — **always shut down Linux cleanly before flipping `SW1`!** Rear `M8` `5.5 × 2.1 mm` barrel jack (`X = +76`) wires directly through a **`7.5 A` inline blade fuse** to the pack's separate BMS charge input (use silicone dust cap when unplugged; add a `10SQ045` Schottky diode only if using a common-port BMS pack). Always charge via the barrel jack with a dedicated **`14.6 V` (`4S` LiFePO4 CC/CV) `≤ 4–5 A` charger** (standard barrel jacks overheat above `5 A`) with `SW1 = OFF` (or `SW1 = WALL` to run tethered while charging the isolated battery!). Never use lead-acid, `3S` Li-ion, or unregulated `12 V` bench supplies.
- **`XH-M609` LVC Setting:** Set cutoff **`11.2 V`** (`2.80 V/cell`) and reconnect **`12.4 V`** (`diff = 1.2 V`) ahead of the typical `10.6 V` pack BMS hard trip.

---

## 3. Pre-Power Bring-Up Checklist

1. **Calibrate `LTC3780 #1, #2, #3` unloaded** to **`12.00 V`** and set current limits (`#2`: `~6–8 A`, `#1/#3`: `~12 A`) before attaching any servo or amplifier.
2. **Verify `5 V 5 A` buck output** is **`5.00–5.10 V`** unloaded before connecting the USB Hub or `ESP32-P4-Core`.
3. **Check polarity & continuity** on `SW1`, `25 A` fuse, `10SQ045` diode, and `XT60E-M` (`+` flat side / `-` chamfered side).
4. **Verify zero USB VBUS back-power:** With `SW1 = OFF` and an external laptop plugged into rear `IN2`, confirm `ESP32-P4` and `UNO Q` `5 V` rails remain at `0 V`.
5. **Verify `74AHCT126` idle state:** Confirm `10 kΩ` pull-downs on `OE_1..3` keep servo `DATA` lines floating high via `10 kΩ` pull-ups during ESP32 reset.
