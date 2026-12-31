#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline validation suite for CotBot(TM) v02.00 ROS 2 workspace (zero ROS install required)."""

from __future__ import annotations

import ast
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROS2_DIR = Path(__file__).resolve().parent.parent
URDF_DIR = ROS2_DIR / "gazebo/cotbot_description/urdf"
CTRL_DIR = ROS2_DIR / "gazebo/cotbot_gazebo/config"
sys.path.insert(0, str(ROS2_DIR / "drivers/cotbot_drivers"))

from cotbot_drivers import kinematics as K  # noqa: E402

EXPECTED_ROBOTS = [
    ("cotbot_desktop_ard", 2, "controllers_desktop.yaml"),
    ("cotbot_tabletop_am200_ard", 16, "controllers_tabletop_am200.yaml"),
    ("cotbot_mobile_am200_ard", 19, "controllers_mobile_am200.yaml"),
]


def main() -> None:
    # 1. Verify all 3 UNO Q URDF + SRDF pairs parse cleanly & match expected movable DOF + controller YAML joints
    for name, expected_dof, ctrl_yaml in EXPECTED_ROBOTS:
        u_path = URDF_DIR / f"{name}.urdf"
        s_path = URDF_DIR / f"{name}.srdf"
        c_path = CTRL_DIR / ctrl_yaml
        assert u_path.exists(), f"Missing {u_path}"
        assert s_path.exists(), f"Missing {s_path}"
        assert c_path.exists(), f"Missing {c_path}"

        u_root = ET.fromstring(u_path.read_text(encoding="utf-8"))
        s_root = ET.fromstring(s_path.read_text(encoding="utf-8"))
        assert u_root.attrib["name"] == name
        assert s_root.attrib["name"] == name

        movable = [j.attrib["name"] for j in u_root.findall("joint") if j.attrib["type"] != "fixed"]
        assert len(movable) == expected_dof, f"{name}: expected {expected_dof} movable joints, got {len(movable)}"

        ctrl_txt = c_path.read_text(encoding="utf-8")
        for jn in movable:
            assert jn in ctrl_txt, f"{name}: movable joint '{jn}' missing from {ctrl_yaml}"
        print(f"OK [URDF+SRDF+YAML] {name}: {expected_dof} movable DOF matched 1:1 with {ctrl_yaml}")

    # 2. Verify Python syntax of every ROS 2 driver, software node & example
    py_files = list((ROS2_DIR / "drivers").rglob("*.py")) + list((ROS2_DIR / "examples").rglob("*.py"))
    for pf in py_files:
        ast.parse(pf.read_text(encoding="utf-8"), filename=str(pf))
    print(f"OK [SYNTAX] parsed {len(py_files)} ROS 2 Python driver & example files cleanly")

    # 3. Verify kinematics limits & height-aware safety envelope
    assert abs(K.clamp_joint("head_pan_joint", math.radians(170.0)) - math.radians(135.0)) < 1e-6
    assert abs(K.clamp_joint("scissor_lift_joint", 0.50) - 0.355) < 1e-6
    assert K.safety_limits_for_lift(0.05) == (0.80, 1.50, 1.50)
    assert K.safety_limits_for_lift(0.15) == (0.40, 0.80, 0.90)
    assert K.safety_limits_for_lift(0.30) == (0.20, 0.50, 0.50)
    print("OK [KINEMATICS] AM-ARM200, Hybrid Pan +-135 deg & Scissor Height-Safety checks passed!")


if __name__ == "__main__":
    main()
