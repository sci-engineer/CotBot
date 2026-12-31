# SPDX-License-Identifier: Apache-2.0
"""Cross-platform zero-dependency host controllers for CotBot(TM) v02.00 AM-ARM200 & Diff-Drive Scissor Base.

Author: Mandeep Singh Bhatia (Founder, sci.engineer(TM))
Works on Linux (x86_64/ARM64), macOS, and Windows with pure Python 3.10+ stdlib (no ROS required).
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field


# Exact CAD limits (degrees) matching build123d/arms/am-arm200/am200_params.py & v02.00 URDFs
AM200_JOINT_LIMITS_DEG: dict[str, tuple[float, float]] = {
    "shoulder_pan": (-150.0, 150.0),
    "shoulder_lift": (-85.0, 75.0),
    "elbow_flex": (-95.0, 80.0),
    "wrist_flex": (-55.0, 95.0),
    "wrist_yaw": (-90.0, 90.0),
    "wrist_roll": (-160.0, 160.0),
    "gripper": (-5.0, 95.0),
}

AM200_PRESETS_DEG: dict[str, dict[str, float]] = {
    "home": {"shoulder_pan": 0.0, "shoulder_lift": -40.0, "elbow_flex": 60.0, "wrist_flex": 25.0, "wrist_yaw": 0.0, "wrist_roll": 0.0, "gripper": 0.0},
    "ready": {"shoulder_pan": 10.0, "shoulder_lift": -18.0, "elbow_flex": 34.0, "wrist_flex": 32.0, "wrist_yaw": -10.0, "wrist_roll": 0.0, "gripper": 35.0},
    "tabletop_reach": {"shoulder_pan": 0.0, "shoulder_lift": 22.0, "elbow_flex": 38.0, "wrist_flex": 30.0, "wrist_yaw": 0.0, "wrist_roll": 0.0, "gripper": 60.0},
}

SCISSOR_PRESETS_M: dict[str, float] = {
    "bed": 0.000,         # Plat Z = 464.7 mm (drive mode, lowest CG)
    "desk": 0.050,        # Plat Z = 514.7 mm (office / study desk 72-76 cm)
    "kitchen": 0.150,     # Plat Z = 614.7 mm (kitchen counter 88-92 cm)
    "high_shelf": 0.355,  # Plat Z = 819.7 mm (upper cabinets / high lab shelf)
}

WHEEL_RADIUS_M = 0.076
TRACK_WIDTH_M = 0.536


def safety_limits_for_lift(lift_m: float) -> tuple[float, float, float]:
    """Return (max_v_mps, max_accel_mps2, max_w_rps) matching CotBot v02.00 stability envelope."""
    if lift_m <= 0.060:
        return (0.80, 1.50, 1.50)
    if lift_m <= 0.180:
        return (0.40, 0.80, 0.90)
    return (0.20, 0.50, 0.50)


@dataclass
class AM200ArmClient:
    """Zero-dependency client for a 6+1 DOF AM-ARM200 (3x STS3095 + 4x STS3215) in sim or serial mode."""

    side: str = "left"
    sim: bool = True
    joints_deg: dict[str, float] = field(default_factory=lambda: dict(AM200_PRESETS_DEG["home"]))

    def set_joints_deg(self, targets: dict[str, float]) -> dict[str, float]:
        for name, val in targets.items():
            if name not in AM200_JOINT_LIMITS_DEG:
                raise KeyError(f"Unknown AM-ARM200 joint '{name}'")
            lo, hi = AM200_JOINT_LIMITS_DEG[name]
            self.joints_deg[name] = max(lo, min(hi, float(val)))
        return dict(self.joints_deg)

    def move_preset(self, preset_name: str) -> dict[str, float]:
        if preset_name not in AM200_PRESETS_DEG:
            raise KeyError(f"Unknown AM-ARM200 preset '{preset_name}'")
        pose = dict(AM200_PRESETS_DEG[preset_name])
        if self.side == "right":
            pose["shoulder_pan"] = -pose["shoulder_pan"]
            pose["wrist_yaw"] = -pose["wrist_yaw"]
        return self.set_joints_deg(pose)


@dataclass
class MobilityScissorClient:
    """Cross-platform client for CotBot(TM) v02.00 Diff-Drive Mobility Base + TR12x2 Scissor Lift."""

    sim: bool = True
    lift_m: float = 0.0
    x_m: float = 0.0
    y_m: float = 0.0
    yaw_rad: float = 0.0
    estop: bool = False

    def set_lift_preset(self, preset: str) -> float:
        if preset not in SCISSOR_PRESETS_M:
            raise KeyError(f"Unknown scissor preset '{preset}' (use {list(SCISSOR_PRESETS_M)})")
        return self.set_lift_m(SCISSOR_PRESETS_M[preset])

    def set_lift_m(self, target_m: float) -> float:
        if self.estop:
            return self.lift_m
        self.lift_m = max(0.0, min(0.355, float(target_m)))
        return self.lift_m

    def send_cmd_vel(self, v_mps: float, w_rps: float, dt_s: float = 0.1) -> dict[str, float]:
        if self.estop:
            return {"v_mps": 0.0, "w_rps": 0.0, "left_rad_s": 0.0, "right_rad_s": 0.0}
        max_v, _max_a, max_w = safety_limits_for_lift(self.lift_m)
        v = max(-max_v, min(max_v, float(v_mps)))
        w = max(-max_w, min(max_w, float(w_rps)))
        wl = (v - 0.5 * TRACK_WIDTH_M * w) / WHEEL_RADIUS_M
        wr = (v + 0.5 * TRACK_WIDTH_M * w) / WHEEL_RADIUS_M
        if self.sim:
            self.x_m += v * math.cos(self.yaw_rad) * dt_s
            self.y_m += v * math.sin(self.yaw_rad) * dt_s
            self.yaw_rad += w * dt_s
        return {"v_mps": v, "w_rps": w, "left_rad_s": wl, "right_rad_s": wr}

    def format_mcu_json_vel(self, v_mps: float, w_rps: float) -> str:
        res = self.send_cmd_vel(v_mps, w_rps, dt_s=0.0)
        return json.dumps({"cmd": "vel", "v": round(res["v_mps"], 4), "w": round(res["w_rps"], 4)})
