# CotBot™ `v02.00` — Worldwide COTS Mechanical Parts & Dimensions (`mechanical/cots-parts/`)

**CotBot™** by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CC BY 4.0

Every bearing, aluminum extrusion, steel shaft, leadscrew, spring, wheel, caster, servo, gearmotor, limit switch, screw, nut, and heat-set insert in **CotBot™ `v02.00`** is a **100% worldwide off-the-shelf (COTS)** standard part (`M2` / `M3` / `M4` / `M5` / `M6` / `M8`; **`M2.5` is eliminated**).

- **Detailed Fasteners, Captive Nuts & Heat-Set Inserts Guide:** [`fasteners-and-inserts.md`](fasteners-and-inserts.md)
- **Machine-Readable COTS Mechanical Hardware CSV:** [`cots-hardware.csv`](cots-hardware.csv)

---

## 1. Aluminum Extrusion Cut List (Zero-Waste Stock Optimization!)

| Profile | Stock to Buy | Exact Cut List (`mm`) | Used In | End-Core Prep |
|---|---|---|---|---|
| **European `2020` T-Slot** (`20 × 20 mm`, `6 mm` slot, `Ø4.2 mm` core) | **Full Mobile: `5 × 1,000 mm` bars (`4,240 mm` used)**<br>Tabletop Unified `+210 mm` Towers: `2 × 1,000 mm` (`1,640 mm`)<br>Mobile Base Only: `1 × 1,000 mm` (`720 mm`) | `4 × 380 mm` (`1,520`) + `4 × 180 mm` (`720`) + `6 × 60 mm` (`360`) + `8 × 205 mm` (`1,640`) *(Unified `+210 mm` towers shared 1:1 by Tabletop & Mobile!)* | Scissor guide-rail backbones (`4 × 380`), `180 mm`-bay chassis corner pillars (`4 × 180`), open `60 mm` sensor-mezzanine standoffs (`6 × 60`), and unified elevated `AM-ARM200` arm pedestal tower columns (`8 × 205`) | Tap `M5 × 0.8` both ends on pillar/standoff/tower pieces *(or use zero-tap COTS `M5 × 16` self-tapping extrusion screws / `M4` thru-rod fallback)* |
| **European `2040` T-Slot** (`20 × 40 mm`, `6 mm` slot, twin `Ø4.2 mm` cores @ `20 mm` pitch) | **`2 × 1,000 mm` bars** (`1,310 mm` used) | `1 × 310 mm` + `8 × 125 mm` (`1,000 mm`) | `1 × 310 mm` scissor lower driven crossbeam + `4 ×` paired `125 mm` `45°`-rotated caster risers (`180 mm` bay) | Tap `M5 × 0.8` both ends of all `9` pieces *(or use `M5 × 16` thread-forming CSK extrusion screws)* |

---

## 2. Bearings, Shafts, Leadscrew, Springs, Wheels & Magnets

| Component | Exact Specification / Dimensions | Qty | Subsystem |
|---|---|---:|---|
| **Thin-Section Ball Bearing (`6808-2RS`)** | `40 × 52 × 7 mm` rubber-sealed (`ID 40, OD 52, W 7`) | `4` | Core Pan (`2`) + Tilt (`2`) turntable axes |
| **Deep-Groove Ball Bearing (`608-2RS`)** | `8 × 22 × 7 mm` rubber-sealed | `4` | Option 1 BLDC Hub Diff-Drive Compliant Rocker pivots (`2` per side; internal hub bearings eliminate outrigger caps; Option 2 geared pods add `+2` for stub axles) |
| **Guide Roller Ball Bearing (`6000-2RS`)** | `10 × 26 × 8 mm` rubber-sealed | `4` | Double-X Scissor Lift guide-plate track rollers (`2` lower, `2` upper) |
| **Axial Thrust Ball Bearing (`51101`)** | `12 × 26 × 9 mm` 3-piece thrust ball bearing | `2` | Twin axial thrust bearings on `TR12×2` scissor leadscrew bulkhead |
| **Pillow Block Bearing (`KP001`)** | `Ø12 mm` bore, `56 mm` mount pitch (`M6`) | `2` | Scissor leadscrew front pillow block & rear thrust bulkhead |
| **Self-Locking Leadscrew (`TR12×2`) + Brass Nut** | `TR12×2` (`Ø12 mm`, `2 mm` single-start pitch, `λ = 3.31°` unconditionally self-locking!) × **`300 mm` L** + flanged brass nut + `M12` lock collar | `1 set` | Motorized Double-X Scissor Lift (`~300 kgf` static hold with motor unpowered!) |
| **Hardened Steel Shafts (`Ø10 mm` h6/1045)** | `5 × 364 mm` (cross-axles) + `4 × 36 mm` (rear fixed pivots) + `2 × 42 mm` (lower `2040` stub pins) | `11` | Double-X Scissor Lift trusses (`26 × Ø10 mm` set-screw lock collars + `8 × Ø10 × Ø18 × 1.1 mm` bronze thrust washers) |
| **ISO 10243 Compression Die Springs (Blue / Medium)** | `Ø20 mm` OD × `Ø10 mm` ID × `50 mm` free length | `2` | Diff-Drive Compliant Rocker suspension (`+8 mm` droop / `-6 mm` bump) |
| **Roller-Lever Limit Switches (`KW12` / `SS-5GL2`)** | `20 × 6.4 × 10.2 mm` SPDT (`M2` @ `9.5 mm` pitch), wired **NC** fail-safe | `2` | Scissor Lift Lower (`bed 0 mm`) & Upper (`361.3 mm`) horizontal brackets (`lift_limit_switch_bracket.3mf`) |
| **Drive Wheels (`Ø165 mm` BLDC Hub Primary / `Ø152 mm` Option 2)** | **Option 1 Primary:** `2 × 6"–6.5"` (`Ø165 × 48 mm`) `24 V` BLDC hub wheels (`Ø16 mm` D-flat axle) · **Option 2 Alt:** `2 × Ø152 × 42 mm` PU wheels (`Ø10 mm` stub axle) | `2` | Diff-Drive Mobility Base (`40 mm` ground clearance, `544 mm` track) |
| **Heavy-Duty Swivel Casters (`Ø75 mm`)** | `Ø75 × 26 mm` PU wheel, `95 mm` total installed height, `56 × 56 mm` plate w/ `45 × 45 mm` `M6` hole pattern | `4` | Diff-Drive Mobility Base corners (bolted to `caster_mount_plate.dxf`) |
| **`2020` Die-Cast 90° Corner Gussets** | `20 × 20 × 17 mm` European `2020` cast aluminum L-gusset (`M5` slots) | `8` | Secures `chassis_long_rib` (`×2`) to `mobility_lower_deck` & `mobility_sensor_deck` |
| **Neodymium Disc Magnets (`N52`)** | `Ø5.0 × 2.0 mm` | `4` (`mcu`) / `8` (`ard`) | Flush magnetic snap-on camera privacy shutters |
| **Spiral Cable Wrap / PET Braided Sleeve** | `Ø12–16 mm` flexible wrap (`~1.2 m`) | `1` | Pinch-free rear signal umbilical (`plinth_mobility` → `mobility_upper_deck`) |
| **Rubber Feet** | Desktop: `4 × Ø12 mm` silicone bumpers · Tabletop `AM-ARM200`: `6 × Ø28 × 18 mm` bolt-on rubber feet | `4` or `6` | Flush desk grip & underside nut clearance |

---

## 3. Actuators & Motors (Dimensions & Specs)

| Actuator / Motor | Envelope & Interface | Rated Torque / Speed | Qty & Where Used |
|---|---|---|---|
| **Waveshare `ST3215-HS`** (`7.4–12 V`, serial bus) | `45.2 × 24.7 × 35.0 mm`, dual-bearing `12-bit` magnetic encoder, `2 × M2` front/rear mounts | `20 kg·cm` · `106 RPM` | **`2`** — Core Head Pan (`ID 1`) & Tilt (`ID 2`) |
| **Feetech `STS3095`** (`12 V`, serial bus) | `65.0 × 30.0 × 48.0 mm`, `Ø24 mm` horn (`18 mm` PCD) | `95 kg·cm` (`9.32 N·m`) · `31 RPM` | **`3` per `AM-ARM200`** (`6` dual-arm) — `J1` Pan, `J2` Shoulder Lift, `J3` Elbow Flex |
| **Feetech `STS3215`** (`12 V`, serial bus) | `45.2 × 24.7 × 35.0 mm`, `Ø19.2 mm` horn (`14 mm` PCD) | `30 kg·cm` (`2.94 N·m`) · `50 RPM` | **`4` per `AM-ARM200`** (`8` dual-arm) — `J4` Wrist Flex, `J5` Wrist Yaw, `J6` Wrist Roll, `J7` Gripper |
| **`6"–6.5"` (`Ø165 mm`) `24 V` *(or `36 V`)* `250–350 W` BLDC Hub Motor Wheel** *(Option 1 Primary)* | `Ø165 × 48 mm` airless tyre, single-sided `Ø16 mm` D-flat (`14 mm`) shaft (`L = 50 mm`), Hall sensors (e.g., Robu.in `Yalu 6" 24 V` or `36 V` hoverboard hub / opt. `ZLTECH ZLLG6.5ASM250`) | `8–15 N·m` peak · `0–150+ RPM` (driven by worldwide COTS **`2 × ZS-X11H` `6–60 V 400 W` / `JYQD` `12–36 V 500 W`** Hall BLDC drivers; opt. quiet-FOC upgrades: `ODESC` / `MKS XDrive` / `VESC` / `Hoverboard FOC` / `ZLAC8015D`) | **`2`** — Option 1 Diff-Drive Compliant Rocker pods (`2× 5 mm` metal `hub_axle_clamp.dxf` each) |
| **`NEMA 23` `2.2–2.4 N·m` Stepper Motor + `TB6600` Driver** *(Scissor Lift + Swappable Option 2 Wheel Pods!)* | `57.2 × 57.2 × 76–82 mm`, `47.14 mm` `4 × M5` flange, `Ø8.0 mm` D-shaft (`21–24 mm`), `2.8–4.0 A` (e.g., StepperOnline `23HS32-4004S` / Robu.in `Rtelligent 57AM24`) | `2.2–2.4 N·m` holding → `4.5–5.5 N·m` at `TR12×2` via `2.5:1` (`16 T : 40 T`) lift gears; `~6–6.5 N·m`/wheel (`5,000 steps/rev`) via `3.125:1` (`16 T : 50 T`) on Option 2 wheel pods! | **`1`** (Scissor Lift) + optional **`2`** (Option 2A Diff-Drive Rocker) or **`4`** (Option 2B 4WD Omni/Mecanum — replaces hard-to-find `42 mm` DC planetary gearmotors!) |
