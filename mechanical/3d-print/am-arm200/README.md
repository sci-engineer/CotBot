# `AM-ARM200` (`6+1` DOF Manipulator Links) — Upstream Attribution & Print Guide

**CotBot™** adaptations by **`sci.engineer™`** · Author: **Mandeep Singh Bhatia** (Founder) · **License:** CERN-OHL-P-2.0 / Apache-2.0 (see [`NOTICE`](../../../NOTICE))

> **Upstream Open-Source Project Attribution**
> - **Original Project:** **[`AM-ARM` (`AM-ARM200` / `am-arm200pro`)](https://github.com/liyiteng/AM-ARM)**
> - **Original Author:** **Li Yiteng (`liyiteng`)**
> - **Upstream Repository:** [https://github.com/liyiteng/AM-ARM](https://github.com/liyiteng/AM-ARM)
> - **Original License:** **Apache License, Version 2.0 (`Apache-2.0`)**
>
> CotBot™ `v02.00` credits and derives its `6+1` DOF robotic arm kinematic architecture, link lengths (`522.5 mm` reach, `1.0 kg` rated payload), and `7`-servo actuator layout (`3 × Feetech STS3095` + `4 × Feetech STS3215`) from the open-source **`liyiteng/AM-ARM`** project. See the repository root [`LICENSE`](../../../LICENSE) and [`NOTICE`](../../../NOTICE) for full license and attribution terms.

---

## CotBot™ `v02.00` Adaptations Included Here

- Parametric `build123d` single-solid links pre-oriented flat on `Z = 0` with printer-agnostic OrcaSlicer `Metadata/model_settings.config` overrides tuned for **PETG-HS** (`SLIM30-ULTRA` build-plate-only supports, `~660 g` filament + `88.65 g` supports per arm)
- `138 × 126 mm` base flange (`4 × M5` on `80 × 60 mm` pitch) mating directly onto CotBot™'s unified **`+210 mm` bolted `2020` arm wing towers** (shared 1:1 by Tabletop Config 2 and Full Mobile Config 3)
- Integrated underside `36 × 36 mm` (`28 × 28 mm` `4 × M2`) wrist camera bracket on `am200_gripper_body.3mf`
- Recommended **2-Zone Parallel Power Trunk** (`18 AWG` direct to `J1`/`J2`, `16 AWG` to `J3`, `1000 µF / 25 V` base cap, stock `22 AWG` daisy chain on `J4–J7` only) — see [`../../assembly-guide/wiring-and-electronics.md`](../../assembly-guide/wiring-and-electronics.md)

---

## Included `.3mf` Files (`8` Parts per Arm — Print `2×` Sets for Dual Arms)

| File | Description | Print Settings |
|---|---|---|
| `am200_base.3mf` | Base pedestal (`138 × 126 mm` flange, `4× M5` `80 × 60 mm`, vertical `STS3095` `M1`) | 4W / 30% gyroid · `SLIM30-ULTRA` |
| `am200_shoulder.3mf` | Shoulder pan-to-lift turret (`STS3095` `M2`) | 4W / 30% gyroid · `SLIM30-ULTRA` |
| `am200_upper_arm.3mf` | `134.94 mm` dual-clevis upper arm beam (`J2 → J3`, `STS3095` `M3`) | 4W / 30% gyroid · `SLIM30-ULTRA` |
| `am200_lower_arm.3mf` | `198.46 mm` arched double-truss forearm (`J3 → J4`, `STS3215` `M4`) | 4W / 30% gyroid · `SLIM30-ULTRA` |
| `am200_wrist_pitch.3mf` | 6th-DOF wrist pitch-to-yaw cross-bracket (`J4 → J5`) | 4W / 30% gyroid · `SLIM30-ULTRA` |
| `am200_wrist_yaw.3mf` | Stacked dual-servo wrist yaw-to-roll housing (`STS3215` `M5` + `M6`) | 4W / 30% gyroid · `SLIM30-ULTRA` |
| `am200_gripper_body.3mf` | Gripper chassis, serrated fixed jaw & underside `36 × 36 mm` wrist camera mount (`STS3215` `M7`) | 4W / 40% gyroid · `SLIM30-ULTRA` |
| `am200_moving_jaw.3mf` | Serrated upper moving gripper finger | 4W / 100% gyroid · `SLIM30-ULTRA` |
