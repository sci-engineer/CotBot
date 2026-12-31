#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""CotBot(TM) v02.00 Cross-Platform Demo: Dual AM-ARM200 + Diff-Drive Mobility + Height-Safe Scissor Lift.

Runs completely ROS-free on Linux, macOS, or Windows in simulation (`--sim`, default).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cotbot_host.mobility_and_arms import AM200ArmClient, MobilityScissorClient, safety_limits_for_lift


def main() -> None:
    parser = argparse.ArgumentParser(description="CotBot v02.00 AM-ARM200 + Diff-Drive + Scissor Lift demo")
    parser.add_argument("--sim", action="store_true", default=True, help="Run in offline simulation mode")
    args = parser.parse_args()

    mob = MobilityScissorClient(sim=args.sim)
    left_arm = AM200ArmClient(side="left", sim=args.sim)
    right_arm = AM200ArmClient(side="right", sim=args.sim)

    print("=== CotBot(TM) v02.00 Cross-Platform Mobility + Scissor + Dual AM-ARM200 Demo ===")
    for preset in ("bed", "desk", "kitchen", "high_shelf"):
        h = mob.set_lift_preset(preset)
        max_v, max_a, max_w = safety_limits_for_lift(h)
        res = mob.send_cmd_vel(0.90, 0.25, dt_s=0.5)
        print(
            f"  Scissor '{preset:10s}' (lift={h*1000:5.1f} mm) | "
            f"Safety cap: v<={max_v:.2f} m/s, a<={max_a:.2f} m/s^2 | "
            f"Req 0.90 -> Clamped v={res['v_mps']:.2f} m/s | Odom=({mob.x_m:.2f}, {mob.y_m:.2f})"
        )

    mob.set_lift_preset("kitchen")
    lp = left_arm.move_preset("tabletop_reach")
    rp = right_arm.move_preset("ready")
    print(f"  Left  AM-ARM200 (6+1 DOF) tabletop_reach: {lp}")
    print(f"  Right AM-ARM200 (6+1 DOF) ready:          {rp}")
    print("OK: Demo completed cleanly.")


if __name__ == "__main__":
    main()
