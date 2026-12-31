# CotBot™ `v02.00` — Legal Disclaimer, Safety Warning & Pre-Build Verification Checklist

**Project:** CotBot™ `v02.00` (Open Modular DIY Robotics Platform)  
**Author & Creator:** **Mandeep Singh Bhatia** (Founder)  
**Organization:** **`sci.engineer™`** (SciEngineer Robotics Corporation)  
**Licenses:** CERN-OHL-P-2.0 (Hardware) · Apache-2.0 (Software & Configurator) · CC BY 4.0 (Documentation) — see [`LICENSE`](LICENSE) & [`NOTICE`](NOTICE).

---

> [!CAUTION]
> **EXPERIMENTAL / UNVERIFIED OPEN DIY PROJECT — READ BEFORE BUILDING OR POWERING ON**
>
> All mechanical CAD designs, `.3mf` 3D-print files, `.dxf` laser-cut plates, Bills of Materials, electrical schematics, wiring diagrams, firmware, host libraries, configurator outputs, and ROS 2 / URDF / simulation files in **CotBot™ `v02.00`** are **under active development and have NOT yet been fully physically verified, bench-tested, corrected, or certified**.
>
> Designs, dimensions, tolerances, circuit schematics, pinouts, fuse ratings, BOM specifications, and software **may contain errors, omissions, or defects** and are subject to ongoing correction and revision. **Do NOT assume any file is error-free or safe without performing your own independent engineering review and bench verification first.**

---

## 1. Mandatory Builder Pre-Build & Bring-Up Verification Checklist

Because CotBot™ is an **unverified DIY open-source project**, every builder **must** independently inspect, verify, test, and (where needed) correct each subsystem before full assembly or unattended operation:

### A. Fabrication & Mechanical Safety
- [ ] **Check all `.dxf` cut files before ordering:** Independently verify plate thickness (`3.0 mm` hybrid / `5.0 mm` 6061-T6 aluminum), outer dimensions, hole sizes, and shop kerf/pierce tolerances before paying a laser-cutting vendor.
- [ ] **Test-print fit & gear coupons first:** Print small fit checks (`M3`/`M5` captive hex-nut pockets, `6808-2RS` bearing seats, and `16T:40T` / `16T:50T` spur gear mesh) in dry **PETG-HS** (never plain PLA for structural, gear, or warm-regulator parts) before printing full shells or arms.
- [ ] **Verify scissor-lift leadscrew self-locking hardware:** Confirm you are installing a **single-start `TR12×2` (`2 mm` lead) trapezoidal leadscrew** (`λ ≈ 3.31°`) — **NEVER** substitute a multi-start `TR12×8` leadscrew or a ballscrew, which can back-drive and drop the upper robot violently on power loss.
- [ ] **Inspect structural fasteners & tip-over stability:** Verify all load-bearing bolts (`M5`/`M6`/`M8`), nyloc nuts, washers, shear webs, and battery retention clamps are tight and secure before mounting the torso, arms, or payload.

### B. Electrical, Power & LiFePO4 Battery Safety
- [ ] **Audit every schematic & pinout against your actual hardware:** COTS breakout boards, motor drivers, relays, and MCU boards vary across vendors and revisions. Verify every pin label, voltage rating, and polarity with a multimeter before applying power.
- [ ] **Continuity & short-circuit test first:** Check for shorts between `+V` and `GND` on every power rail and every battery/SMPS harness using a multimeter before connecting any battery or wall supply.
- [ ] **Pre-calibrate every `LTC3780` unloaded:** Adjust every `LTC3780` output to **`12.00 V`** and set current limits **before** connecting servos, SBCs, or head electronics.
- [ ] **Verify `24 V` (`8S`) logic regulation & DC E-Stop relay:** Confirm the `9–36 V → 5.0 V / 5 A` buck outputs a clean **`5.00 V`** before connecting any Mobility MCU (`8S` LiFePO4 peaks at **`29.2 V`** and will destroy raw `VIN` inputs). Use an **electromechanical DC relay (`24 V 80 A JD2912` + `1N5408` flyback diode + `33 V` TVS)** — **NEVER** use an AC TRIAC solid-state relay (`SSR-40DA`) on DC power.
- [ ] **Follow `AM-ARM200` parallel power trunking:** Do **not** pull `8–14 A` arm current serially through `J1`'s `2.54 mm` `5264-3P` connector; split `12 V` / `GND` in parallel to `J1`/`J2`/`J3` with a `1000 µF / 25 V` capacitor.
- [ ] **Strict LiFePO4 charging safety & voltage separation:**
  - Permanently label torso `4S` charge ports **`14.6 V 4S LiFePO4 ONLY · MAX 5 A`** and mobile `8S` charge ports **`29.2 V 8S LiFePO4 ONLY · BREAKER OFF TO CHARGE`**.
  - Never mix `4S` (`14.6 V`) and `8S` (`29.2 V`) chargers, never use lead-acid or Li-ion (`3.7 V/cell`) chargers, never exceed `5 A` through a `5.5 × 2.1 mm` barrel jack, and **always press E-Stop + flip the `30 A` DC breaker `OFF`** before charging the mobile base battery.
  - Program and bench-verify `XH-M609` low-voltage cutoffs (`11.2 V` on `4S`, `21.6 V` on `8S`) and install proper inline/blade fuses on every battery feed.

### C. Motion, Firmware & Operational Safety
- [ ] **Bench-test lifted off the floor & unloaded first:** Test wheel drives with the mobility base elevated on sturdy blocks so wheels spin freely; verify hardware E-Stop cuts motor power immediately and `KW12` NC scissor limit switches halt motion cleanly before mounting the torso or lowering onto the floor.
- [ ] **Enforce speed, torque & height interlocks:** Verify firmware and ROS 2 velocity/deceleration limits (`≤ 0.8 m/s` collapsed, `≤ 0.4 m/s` kitchen height, `≤ 0.2 m/s` high shelf), arm torque/current limits, and soft joint stops before autonomous navigation or manipulation.
- [ ] **Never operate unattended:** Keep hands, hair, clothing, pets, and bystanders clear of moving wheels, scissor-lift pinch points, gears, and high-torque (`95 kg·cm`) robotic arms. Keep a Class ABC/CO₂ fire extinguisher appropriate for electrical/lithium work nearby when testing batteries.

---

## 2. Disclaimer of Warranties and Guarantees

**THIS PROJECT — INCLUDING ALL HARDWARE DESIGNS, CAD MODELS, 3D-PRINT FILES, LASER-CUT PATTERNS, SCHEMATICS, BILLS OF MATERIALS, DOCUMENTATION, CONFIGURATORS, FIRMWARE, SOFTWARE, AND SIMULATION FILES — IS PROVIDED STRICTLY "AS IS" AND "AS AVAILABLE", WITH ALL FAULTS AND WITHOUT GUARANTEE OR WARRANTY OF ANY KIND.**

To the fullest extent permitted by applicable law, **Mandeep Singh Bhatia**, **`sci.engineer™`**, **SciEngineer Robotics Corporation**, and all contributors **expressly disclaim all warranties, guarantees, representations, and conditions**, whether express, implied, statutory, or otherwise, including without limitation:
- Any implied warranties of **merchantability**, **fitness for a particular purpose**, **title**, **accuracy**, **completeness**, **reliability**, or **non-infringement**;
- Any guarantee that the designs, schematics, BOMs, or code are **free of errors, bugs, omissions, mechanical interference, electrical hazards, or safety defects**;
- Any representation of **safety certification or regulatory compliance** (CotBot™ is **NOT** certified under CE, FCC, UL, CSA, BIS, RoHS, ISO 10218, ISO/TS 15066, ISO 13482, IEC 60601, or any consumer, industrial, educational, or medical device standard).

---

## 3. DIY Open-Source Project — Sole User Responsibility & Assumption of Risk

CotBot™ is an **open-source DIY educational and research project**. Constructing and operating electromechanical robots involves **inherent and potentially severe hazards**, including but not limited to:
- **Electrical & battery hazards:** short circuits, electric shock, component overheating, thermal runaway, smoke, explosion, or fire from lithium batteries, chargers, power supplies, or wiring errors;
- **Mechanical & kinetic hazards:** pinching, shearing, entanglement, crushing (including from the motorized scissor lift and `95 kg·cm` robotic arms), collisions, tipping or falling of a heavy (`40–50 kg`) mobile platform, or structural/3D-printed part failure;
- **Fabrication hazards:** hazards associated with 3D printing fumes/heat, soldering, metalworking, sharp laser-cut edges, and power tools;
- **Software & autonomy hazards:** unintended, erratic, or runaway motion caused by firmware bugs, sensor dropouts, misconfiguration, EMI, or network latency.

By downloading, accessing, fabricating, modifying, assembling, wiring, programming, or operating any part of CotBot™, **you acknowledge and agree that**:
1. You have the technical competence required to evaluate and safely work with electronics, lithium batteries, mechanical actuators, and robotics software (or are working under qualified supervision);
2. **You are solely and exclusively responsible** for inspecting, validating, correcting, fusing, shielding, testing, certifying (if required in your jurisdiction), and safely operating anything you build or run; and
3. **You voluntarily assume 100% of all risks** of personal injury, death, fire, property damage, financial loss, or legal/regulatory liability arising from your use of this project.

---

## 4. Limitation of Liability (`sci.engineer™` & Mandeep Singh Bhatia)

**TO THE MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW, IN NO EVENT AND UNDER NO LEGAL THEORY (WHETHER IN CONTRACT, TORT, NEGLIGENCE, STRICT LIABILITY, PRODUCT LIABILITY, STATUTE, OR OTHERWISE) SHALL MANDEEP SINGH BHATIA, `sci.engineer™`, SCIENGINEER ROBOTICS CORPORATION, OR ANY PROJECT CONTRIBUTOR BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, PUNITIVE, OR CONSEQUENTIAL DAMAGES WHATSOEVER** — including, without limitation, bodily injury, death, fire, electrical or battery damage, property damage, loss of data, business interruption, lost profits, cost of replacement parts/fabrication, or third-party claims — arising out of or in any way connected with:
- The mechanical, electrical, thermal, structural, or operational safety of any CotBot™ design or derivative;
- Any error, defect, omission, or unverified specification in the CAD files, `.3mf`/`.dxf` exports, BOMs, schematics, documentation, configurator, firmware, or software; or
- The fabrication, assembly, modification, charging, testing, operation, or misuse of any robot or component built using this repository,

**EVEN IF MANDEEP SINGH BHATIA, `sci.engineer™`, OR SCIENGINEER ROBOTICS CORPORATION HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.**

If any portion of this disclaimer or limitation of liability is held unenforceable under the laws of a particular jurisdiction, that portion shall be enforced to the maximum extent permitted by law, and the remaining provisions shall remain in full force and effect. This document supplements — and does not limit — the warranty disclaimers and liability limitations in [`LICENSE`](LICENSE) (`CERN-OHL-P-2.0`, `Apache-2.0`, and `CC BY 4.0`).
