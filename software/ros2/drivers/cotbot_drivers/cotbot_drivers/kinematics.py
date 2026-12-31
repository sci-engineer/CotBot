# SPDX-License-Identifier: Apache-2.0
"""Pure-Python kinematics, joint limit guards & height-aware safety math for CotBot(TM) v02.00 ROS 2 drivers.

Author: Mandeep Singh Bhatia (Founder, sci.engineer(TM))
Kept free of rclpy imports so unit tests run on any Python 3.10+ host without ROS 2 installed.
"""

from __future__ import annotations

import math

ST3215_TICKS_PER_REV = 4096.0
WHEEL_RADIUS_M = 0.0825
TRACK_WIDTH_M = 0.544
SCISSOR_STROKE_MAX_M = 0.355

# Exact CAD joint limits (radians / metres) matching v02.00 URDFs (Hybrid +-135 deg pan + Dual AM-ARM200 + Scissor Lift)
JOINT_LIMITS_RAD_OR_M: dict[str, tuple[float, float]] = {
    "head_pan_joint": (math.radians(-135.0), math.radians(135.0)),
    "head_tilt_joint": (math.radians(-60.0), math.radians(35.0)),
    "scissor_lift_joint": (0.0, SCISSOR_STROKE_MAX_M),
}

for _side in ("left", "right"):
    JOINT_LIMITS_RAD_OR_M.update({
        f"{_side}_shoulder_pan_joint": (math.radians(-150.0), math.radians(150.0)),
        f"{_side}_shoulder_lift_joint": (math.radians(-85.0), math.radians(75.0)),
        f"{_side}_elbow_flex_joint": (math.radians(-95.0), math.radians(80.0)),
        f"{_side}_wrist_flex_joint": (math.radians(-55.0), math.radians(95.0)),
        f"{_side}_wrist_yaw_joint": (math.radians(-90.0), math.radians(90.0)),
        f"{_side}_wrist_roll_joint": (math.radians(-160.0), math.radians(160.0)),
        f"{_side}_gripper_joint": (math.radians(-5.0), math.radians(95.0)),
    })

JOINT_LIMITS_RAD = JOINT_LIMITS_RAD_OR_M


def clamp_joint(name: str, value: float) -> float:
    bounds = JOINT_LIMITS_RAD_OR_M.get(name)
    if bounds is None:
        return float(value)
    return max(bounds[0], min(bounds[1], float(value)))


def clamp_joint_targets(names: list[str], positions: list[float]) -> dict[str, float]:
    return {n: clamp_joint(n, p) for n, p in zip(names, positions)}


def safety_limits_for_lift(lift_m: float) -> tuple[float, float, float]:
    """Return (max_v_mps, max_accel_mps2, max_w_rps) matching CotBot v02.00 stability margins."""
    if lift_m <= 0.060:
        return (0.80, 1.50, 1.50)
    if lift_m <= 0.180:
        return (0.40, 0.80, 0.90)
    return (0.20, 0.50, 0.50)


def rad_to_st3215_ticks(rad: float, center_tick: int = 2048) -> int:
    ticks = int(round(center_tick + (float(rad) / (2.0 * math.pi)) * ST3215_TICKS_PER_REV))
    return max(0, min(4095, ticks))


def st3215_ticks_to_rad(ticks: float, center_tick: int = 2048) -> float:
    return ((float(ticks) - center_tick) / ST3215_TICKS_PER_REV) * (2.0 * math.pi)
