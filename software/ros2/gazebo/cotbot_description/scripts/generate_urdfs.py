#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate CAD-exact standalone URDF + MoveIt 2 SRDF models for all 3 CotBot(TM) v02.00 UNO Q configurations.

CotBot(TM) by sci.engineer(TM) — Author: Mandeep Singh Bhatia (Founder)

Configurations generated (all in REP-103: +X forward, +Y left, +Z up; units: m, kg, rad):
  1. cotbot_desktop_ard          - Core Hybrid Desktop + Arduino UNO Q 5" Stereo Head (2-DOF)
  2. cotbot_tabletop_am200_ard   - Single-Plate 600x330 Tabletop + plinth_mobility + Dual AM-ARM200 + ard-mod (16-DOF)
  3. cotbot_mobile_am200_ard     - 3-Deck Diff-Drive Mobility Base + TR12x2 Scissor Lift + Dual AM-ARM200 + ard-mod (19-DOF)

(The deferred low-cost ESP32-P4 Core-only URDF/SRDF lives in cotbot-mcu-core/ros2/.)

Run:
    python3 release/v02.00/software/ros2/gazebo/cotbot_description/scripts/generate_urdfs.py
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

PKG_DIR = Path(__file__).resolve().parent.parent
URDF_OUT = PKG_DIR / "urdf"
SRDF_OUT = PKG_DIR / "urdf"


def box_inertia(m: float, lx: float, ly: float, lz: float) -> tuple[float, float, float]:
    return (
        m * (ly * ly + lz * lz) / 12.0,
        m * (lx * lx + lz * lz) / 12.0,
        m * (lx * lx + ly * ly) / 12.0,
    )


def cyl_inertia_z(m: float, r: float, h: float) -> tuple[float, float, float]:
    ixx = m * (3.0 * r * r + h * h) / 12.0
    return (ixx, ixx, 0.5 * m * r * r)


def cyl_inertia_y(m: float, r: float, h: float) -> tuple[float, float, float]:
    ixz = m * (3.0 * r * r + h * h) / 12.0
    return (ixz, 0.5 * m * r * r, ixz)


def fmt_inertial(m: float, xyz: tuple[float, float, float], ixyz: tuple[float, float, float]) -> str:
    return (
        f'    <inertial>\n'
        f'      <origin xyz="{xyz[0]:.5f} {xyz[1]:.5f} {xyz[2]:.5f}" rpy="0 0 0"/>\n'
        f'      <mass value="{m:.4f}"/>\n'
        f'      <inertia ixx="{ixyz[0]:.6f}" ixy="0" ixz="0" iyy="{ixyz[1]:.6f}" iyz="0" izz="{ixyz[2]:.6f}"/>\n'
        f'    </inertial>'
    )


def fmt_box(lx: float, ly: float, lz: float) -> str:
    return f'<box size="{lx:.5f} {ly:.5f} {lz:.5f}"/>'


def fmt_cyl(r: float, length: float) -> str:
    return f'<cylinder radius="{r:.5f}" length="{length:.5f}"/>'


MATERIALS_XML = """  <material name="cotbot_shell_white"><color rgba="0.90 0.91 0.93 1.0"/></material>
  <material name="cotbot_birch_panel"><color rgba="0.80 0.68 0.52 1.0"/></material>
  <material name="cotbot_dark_grey"><color rgba="0.18 0.20 0.24 1.0"/></material>
  <material name="cotbot_alu"><color rgba="0.75 0.78 0.82 1.0"/></material>
  <material name="cotbot_steel"><color rgba="0.30 0.34 0.40 1.0"/></material>
  <material name="cotbot_accent_orange"><color rgba="0.86 0.36 0.18 1.0"/></material>
  <material name="cotbot_screen_blue"><color rgba="0.06 0.12 0.22 1.0"/></material>
  <material name="cotbot_tire_grey"><color rgba="0.20 0.22 0.25 1.0"/></material>
  <material name="cotbot_estop_red"><color rgba="0.85 0.12 0.12 1.0"/></material>
  <material name="cotbot_arm_teal"><color rgba="0.14 0.54 0.62 1.0"/></material>"""


class RobotBuilder:
    def __init__(self, name: str, ledger: str):
        self.name = name
        self.ledger = ledger
        self.links: list[str] = []
        self.joints: list[str] = []
        self.gz_blocks: list[str] = []
        self.ros2_ctrl_joints: list[dict[str, str]] = []
        self.adjacent_pairs: list[tuple[str, str]] = []
        self.extra_disabled_pairs: list[tuple[str, str]] = []
        self.link_names: list[str] = []

    def add_empty_link(self, name: str) -> None:
        self.link_names.append(name)
        self.links.append(f'  <link name="{name}"/>')

    def add_link(
        self,
        name: str,
        mass: float,
        inertia: tuple[float, float, float],
        com_xyz: tuple[float, float, float],
        visuals: Iterable[tuple[tuple[float, float, float], tuple[float, float, float], str, str]],
        collisions: Iterable[tuple[tuple[float, float, float], tuple[float, float, float], str]],
    ) -> None:
        self.link_names.append(name)
        parts = [f'  <link name="{name}">', fmt_inertial(mass, com_xyz, inertia)]
        for v_xyz, v_rpy, geom, mat in visuals:
            parts.append(
                f'    <visual>\n'
                f'      <origin xyz="{v_xyz[0]:.5f} {v_xyz[1]:.5f} {v_xyz[2]:.5f}" '
                f'rpy="{v_rpy[0]:.5f} {v_rpy[1]:.5f} {v_rpy[2]:.5f}"/>\n'
                f'      <geometry>{geom}</geometry>\n'
                f'      <material name="{mat}"/>\n'
                f'    </visual>'
            )
        for c_xyz, c_rpy, geom in collisions:
            parts.append(
                f'    <collision>\n'
                f'      <origin xyz="{c_xyz[0]:.5f} {c_xyz[1]:.5f} {c_xyz[2]:.5f}" '
                f'rpy="{c_rpy[0]:.5f} {c_rpy[1]:.5f} {c_rpy[2]:.5f}"/>\n'
                f'      <geometry>{geom}</geometry>\n'
                f'    </collision>'
            )
        parts.append("  </link>")
        self.links.append("\n".join(parts))

    def add_fixed_joint(
        self,
        name: str,
        parent: str,
        child: str,
        xyz: tuple[float, float, float],
        rpy: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> None:
        self.adjacent_pairs.append((parent, child))
        self.joints.append(
            f'  <joint name="{name}" type="fixed">\n'
            f'    <parent link="{parent}"/>\n'
            f'    <child link="{child}"/>\n'
            f'    <origin xyz="{xyz[0]:.5f} {xyz[1]:.5f} {xyz[2]:.5f}" '
            f'rpy="{rpy[0]:.5f} {rpy[1]:.5f} {rpy[2]:.5f}"/>\n'
            f'  </joint>'
        )

    def add_moving_joint(
        self,
        name: str,
        jtype: str,
        parent: str,
        child: str,
        xyz: tuple[float, float, float],
        axis: tuple[int, int, int],
        *,
        rpy: tuple[float, float, float] = (0.0, 0.0, 0.0),
        lower: float | None = None,
        upper: float | None = None,
        effort: float = 2.94,
        velocity: float = 4.0,
        damping: float = 0.08,
        friction: float = 0.02,
        cmd_interface: str = "position",
    ) -> None:
        self.adjacent_pairs.append((parent, child))
        lines = [
            f'  <joint name="{name}" type="{jtype}">',
            f'    <parent link="{parent}"/>',
            f'    <child link="{child}"/>',
            f'    <origin xyz="{xyz[0]:.5f} {xyz[1]:.5f} {xyz[2]:.5f}" rpy="{rpy[0]:.5f} {rpy[1]:.5f} {rpy[2]:.5f}"/>',
            f'    <axis xyz="{axis[0]} {axis[1]} {axis[2]}"/>',
        ]
        if jtype in ("revolute", "prismatic"):
            assert lower is not None and upper is not None
            lines.append(
                f'    <limit lower="{lower:.5f}" upper="{upper:.5f}" effort="{effort:.3f}" velocity="{velocity:.3f}"/>'
            )
        elif jtype == "continuous":
            lines.append(f'    <limit effort="{effort:.3f}" velocity="{velocity:.3f}"/>')
        lines.append(f'    <dynamics damping="{damping:.4f}" friction="{friction:.4f}"/>')
        lines.append("  </joint>")
        self.joints.append("\n".join(lines))
        self.ros2_ctrl_joints.append({"name": name, "cmd": cmd_interface})

    def render_urdf(self, controller_yaml_pkg_path: str) -> str:
        ctrl_lines = [
            '  <ros2_control name="CotBotGazeboSystem" type="system">',
            "    <hardware>",
            "      <plugin>gz_ros2_control/GazeboSimSystem</plugin>",
            "    </hardware>",
        ]
        for jc in self.ros2_ctrl_joints:
            ctrl_lines.extend([
                f'    <joint name="{jc["name"]}">',
                f'      <command_interface name="{jc["cmd"]}"/>',
                '      <state_interface name="position"/>',
                '      <state_interface name="velocity"/>',
                "    </joint>",
            ])
        ctrl_lines.append("  </ros2_control>")

        gz_ctrl = (
            "  <gazebo>\n"
            '    <plugin filename="gz_ros2_control-system" name="gz_ros2_control::GazeboSimROS2ControlPlugin">\n'
            f"      <parameters>{controller_yaml_pkg_path}</parameters>\n"
            "    </plugin>\n"
            "  </gazebo>"
        )

        return "\n\n".join([
            '<?xml version="1.0"?>',
            f"<!--\n{self.ledger.strip()}\n-->",
            f'<robot name="{self.name}">',
            MATERIALS_XML,
            *self.links,
            *self.joints,
            "\n".join(ctrl_lines),
            gz_ctrl,
            *self.gz_blocks,
            "</robot>",
            "",
        ])


def add_head_and_yoke(rb: RobotBuilder, base_parent: str, base_z0: float, head_variant: str = "ard") -> None:
    """Unified 250 mm support-free neck yoke + shared head_rear + swappable mcu-mod or ard-mod front."""
    pan_x = 0.018
    yoke_z = base_z0 + 0.1005
    tilt_dz = 0.210 - 0.1005  # 0.1095 m

    rb.add_link(
        "neck_yoke_link",
        mass=0.68,
        inertia=box_inertia(0.68, 0.090, 0.250, 0.155),
        com_xyz=(0.0, 0.0, 0.062),
        visuals=[
            ((0.0, 0.0, 0.012), (0.0, 0.0, 0.0), fmt_box(0.090, 0.243, 0.024), "cotbot_dark_grey"),
            ((0.0, 0.103, 0.082), (0.0, 0.0, 0.0), fmt_box(0.090, 0.044, 0.140), "cotbot_dark_grey"),
            ((0.0, -0.103, 0.082), (0.0, 0.0, 0.0), fmt_box(0.090, 0.044, 0.140), "cotbot_dark_grey"),
        ],
        collisions=[((0.0, 0.0, 0.077), (0.0, 0.0, 0.0), fmt_box(0.092, 0.250, 0.154))],
    )
    rb.add_moving_joint(
        "head_pan_joint",
        "revolute",
        base_parent,
        "neck_yoke_link",
        xyz=(pan_x, 0.0, yoke_z),
        axis=(0, 0, 1),  # + turns left (+Y); hybrid laminated top stop = +-135 deg
        lower=math.radians(-135.0),
        upper=math.radians(135.0),
        effort=2.0,
        velocity=6.0,
    )

    is_ard = head_variant == "ard"
    head_link = "ard_head_link" if is_ard else "mcu_head_link"
    head_mass = 0.92 if is_ard else 0.78
    visuals = [
        ((0.0, 0.0, 0.010), (0.0, 0.0, 0.0), fmt_box(0.096, 0.140, 0.150), "cotbot_shell_white"),
        ((0.0485, 0.0, 0.006), (0.0, 0.0, 0.0), fmt_box(0.002, 0.111 if is_ard else 0.095, 0.063 if is_ard else 0.054), "cotbot_screen_blue"),
    ]
    if is_ard:
        visuals.extend([
            ((0.0492, 0.0485, 0.0665), (0.0, 0.0, 0.0), fmt_box(0.0024, 0.026, 0.021), "cotbot_accent_orange"),
            ((0.0492, -0.0485, 0.0665), (0.0, 0.0, 0.0), fmt_box(0.0024, 0.026, 0.021), "cotbot_accent_orange"),
        ])
    else:
        visuals.append(((0.0492, 0.0, 0.064), (0.0, 0.0, 0.0), fmt_box(0.0024, 0.028, 0.022), "cotbot_accent_orange"))

    rb.add_link(
        head_link,
        mass=head_mass,
        inertia=box_inertia(head_mass, 0.096, 0.140, 0.150),
        com_xyz=(-0.005, 0.0, 0.010),
        visuals=visuals,
        collisions=[((0.0, 0.0, 0.010), (0.0, 0.0, 0.0), fmt_box(0.098, 0.142, 0.152))],
    )
    rb.add_moving_joint(
        "head_tilt_joint",
        "revolute",
        "neck_yoke_link",
        head_link,
        xyz=(0.0, 0.0, tilt_dz),
        axis=(0, -1, 0),  # + tilts head UP (+35 deg), - looks DOWN (-60 deg)
        lower=math.radians(-60.0),
        upper=math.radians(35.0),
        effort=4.0,
        velocity=4.9,
    )

    sensors = [
        ("head_tof_link", (0.048, -0.0165, 0.065)),
        ("head_imu_link", (-0.006, -0.026, -0.056)),
    ]
    if is_ard:
        sensors.extend([
            ("head_cam_left_link", (0.048, 0.0485, 0.06253)),
            ("head_cam_right_link", (0.048, -0.0485, 0.06253)),
        ])
    else:
        sensors.extend([
            ("head_cam_link", (0.048, 0.0, 0.064)),
            ("head_radar_link", (0.048, 0.0162, 0.065)),
        ])

    for s_name, s_xyz in sensors:
        rb.add_empty_link(s_name)
        rb.add_fixed_joint(f"{s_name}_joint", head_link, s_name, xyz=s_xyz)

    opt_bases = ("head_cam_left", "head_cam_right", "head_tof") if is_ard else ("head_cam", "head_tof")
    for bname in opt_bases:
        opt = f"{bname}_optical_frame"
        rb.add_empty_link(opt)
        rb.add_fixed_joint(f"{opt}_joint", f"{bname}_link", opt, xyz=(0.0, 0.0, 0.0), rpy=(-math.pi / 2.0, 0.0, -math.pi / 2.0))


def add_am200_arm(rb: RobotBuilder, side: str, parent_link: str, mount_xyz: tuple[float, float, float]) -> None:
    """Add exact CAD 6+1 DOF AM-ARM200 manipulator (3x STS3095 + 4x STS3215, 522.5 mm reach, 1 kg payload)."""
    p = side
    base = f"{p}_arm_base_link"
    rb.add_link(
        base,
        mass=0.34,
        inertia=box_inertia(0.34, 0.138, 0.126, 0.062),
        com_xyz=(-0.009, 0.0, 0.031),
        visuals=[((-0.009, 0.0, 0.031), (0.0, 0.0, 0.0), fmt_box(0.138, 0.126, 0.062), "cotbot_alu")],
        collisions=[((-0.009, 0.0, 0.031), (0.0, 0.0, 0.0), fmt_box(0.140, 0.128, 0.062))],
    )
    rb.add_fixed_joint(f"{p}_arm_mount_joint", parent_link, base, xyz=mount_xyz)

    # J1 shoulder_pan (+Z, +-150 deg, STS3095)
    sh = f"{p}_shoulder_link"
    rb.add_link(
        sh,
        mass=0.38,
        inertia=box_inertia(0.38, 0.078, 0.078, 0.072),
        com_xyz=(0.015, 0.0, 0.036),
        visuals=[((0.015, 0.0, 0.036), (0.0, 0.0, 0.0), fmt_box(0.078, 0.078, 0.072), "cotbot_dark_grey")],
        collisions=[((0.015, 0.0, 0.036), (0.0, 0.0, 0.0), fmt_box(0.080, 0.080, 0.072))],
    )
    rb.add_moving_joint(
        f"{p}_shoulder_pan_joint", "revolute", base, sh,
        xyz=(0.0, 0.0, 0.06256), axis=(0, 0, 1),
        lower=math.radians(-150.0), upper=math.radians(150.0), effort=9.32, velocity=3.25,
    )

    # J2 shoulder_lift (+Y, -85..+75 deg, STS3095) -> upper arm hypot(41.17, 128.51)=134.94 mm
    ua = f"{p}_upper_arm_link"
    rb.add_link(
        ua,
        mass=0.36,
        inertia=box_inertia(0.36, 0.056, 0.068, 0.155),
        com_xyz=(0.021, 0.0, 0.064),
        visuals=[((0.021, 0.0, 0.064), (0.0, 0.309, 0.0), fmt_box(0.044, 0.066, 0.155), "cotbot_dark_grey")],
        collisions=[((0.021, 0.0, 0.064), (0.0, 0.309, 0.0), fmt_box(0.046, 0.068, 0.155))],
    )
    rb.add_moving_joint(
        f"{p}_shoulder_lift_joint", "revolute", sh, ua,
        xyz=(0.02903, 0.0, 0.05822), axis=(0, 1, 0),
        lower=math.radians(-85.0), upper=math.radians(75.0), effort=9.32, velocity=3.25,
    )

    # J3 elbow_flex (+Y, -95..+80 deg, STS3095) -> lower arm hypot(198.43, -3.20)=198.46 mm
    la = f"{p}_lower_arm_link"
    rb.add_link(
        la,
        mass=0.28,
        inertia=box_inertia(0.28, 0.215, 0.052, 0.044),
        com_xyz=(0.099, 0.0, -0.002),
        visuals=[((0.099, 0.0, -0.002), (0.0, 0.0, 0.0), fmt_box(0.215, 0.050, 0.042), "cotbot_dark_grey")],
        collisions=[((0.099, 0.0, -0.002), (0.0, 0.0, 0.0), fmt_box(0.215, 0.052, 0.044))],
    )
    rb.add_moving_joint(
        f"{p}_elbow_flex_joint", "revolute", ua, la,
        xyz=(0.04117, 0.0, 0.12851), axis=(0, 1, 0),
        lower=math.radians(-95.0), upper=math.radians(80.0), effort=9.32, velocity=3.25,
    )

    # J4 wrist_flex (+Y, -55..+95 deg, STS3215)
    wp = f"{p}_wrist_pitch_link"
    rb.add_link(
        wp,
        mass=0.14,
        inertia=box_inertia(0.14, 0.044, 0.046, 0.036),
        com_xyz=(0.014, 0.0, 0.0),
        visuals=[((0.014, 0.0, 0.0), (0.0, 0.0, 0.0), fmt_box(0.044, 0.046, 0.034), "cotbot_arm_teal")],
        collisions=[((0.014, 0.0, 0.0), (0.0, 0.0, 0.0), fmt_box(0.046, 0.048, 0.036))],
    )
    rb.add_moving_joint(
        f"{p}_wrist_flex_joint", "revolute", la, wp,
        xyz=(0.19843, 0.0, -0.00320), axis=(0, 1, 0),
        lower=math.radians(-55.0), upper=math.radians(95.0), effort=2.94, velocity=5.20,
    )

    # J5 wrist_yaw (+Z, +-90 deg, STS3215 — 6th articulating DOF!)
    wy = f"{p}_wrist_yaw_link"
    rb.add_link(
        wy,
        mass=0.18,
        inertia=box_inertia(0.18, 0.068, 0.042, 0.056),
        com_xyz=(0.030, 0.0, -0.010),
        visuals=[((0.030, 0.0, -0.010), (0.0, 0.0, 0.0), fmt_box(0.068, 0.042, 0.054), "cotbot_arm_teal")],
        collisions=[((0.030, 0.0, -0.010), (0.0, 0.0, 0.0), fmt_box(0.070, 0.044, 0.056))],
    )
    rb.add_moving_joint(
        f"{p}_wrist_yaw_joint", "revolute", wp, wy,
        xyz=(0.02813, 0.0, 0.0), axis=(0, 0, 1),
        lower=math.radians(-90.0), upper=math.radians(90.0), effort=2.94, velocity=5.20,
    )

    # J6 wrist_roll (+X, +-160 deg, STS3215) -> gripper body + fixed jaw
    gr = f"{p}_gripper_link"
    rb.add_link(
        gr,
        mass=0.16,
        inertia=box_inertia(0.16, 0.100, 0.044, 0.048),
        com_xyz=(0.042, 0.0, 0.0),
        visuals=[
            ((0.022, 0.0, 0.0), (0.0, 0.0, 0.0), fmt_box(0.044, 0.042, 0.044), "cotbot_dark_grey"),
            ((0.070, 0.0, -0.008), (0.0, 0.0, 0.0), fmt_box(0.060, 0.024, 0.012), "cotbot_alu"),
        ],
        collisions=[((0.048, 0.0, 0.0), (0.0, 0.0, 0.0), fmt_box(0.100, 0.044, 0.046))],
    )
    rb.add_moving_joint(
        f"{p}_wrist_roll_joint", "revolute", wy, gr,
        xyz=(0.06099, 0.0, -0.02424), axis=(1, 0, 0),
        lower=math.radians(-160.0), upper=math.radians(160.0), effort=2.94, velocity=5.20,
    )

    # J7 gripper (-Y, -5..+95 deg, STS3215) -> moving jaw
    jaw = f"{p}_moving_jaw_link"
    rb.add_link(
        jaw,
        mass=0.06,
        inertia=box_inertia(0.06, 0.072, 0.024, 0.016),
        com_xyz=(0.036, 0.0, -0.010),
        visuals=[((0.036, 0.0, -0.010), (0.0, 0.0, 0.0), fmt_box(0.072, 0.024, 0.014), "cotbot_alu")],
        collisions=[((0.036, 0.0, -0.010), (0.0, 0.0, 0.0), fmt_box(0.072, 0.024, 0.016))],
    )
    rb.add_moving_joint(
        f"{p}_gripper_joint", "revolute", gr, jaw,
        xyz=(0.02161, 0.0, 0.02021), axis=(0, -1, 0),
        lower=math.radians(-5.0), upper=math.radians(95.0), effort=2.94, velocity=5.20,
    )

    tcp = f"{p}_tcp_link"
    rb.add_empty_link(tcp)
    rb.add_fixed_joint(f"{p}_tcp_joint", gr, tcp, xyz=(0.100, 0.0, 0.0))


def write_srdf(
    name: str,
    head_link: str,
    has_arms: bool,
    has_lift: bool,
    adjacent_pairs: list[tuple[str, str]],
) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<robot name="{name}">',
        '  <group name="head">',
        '    <chain base_link="neck_yoke_link" tip_link="' + head_link + '"/>',
        '    <joint name="head_pan_joint"/>',
        '    <joint name="head_tilt_joint"/>',
        "  </group>",
        '  <group_state name="home" group="head">',
        '    <joint name="head_pan_joint" value="0.0"/>',
        '    <joint name="head_tilt_joint" value="0.0"/>',
        "  </group_state>",
    ]
    if has_lift:
        lines.extend([
            '  <group name="scissor_lift">',
            '    <joint name="scissor_lift_joint"/>',
            "  </group>",
            '  <group_state name="bed" group="scissor_lift"><joint name="scissor_lift_joint" value="0.0"/></group_state>',
            '  <group_state name="desk" group="scissor_lift"><joint name="scissor_lift_joint" value="0.05"/></group_state>',
            '  <group_state name="kitchen" group="scissor_lift"><joint name="scissor_lift_joint" value="0.15"/></group_state>',
        ])
    if has_arms:
        for side in ("left", "right"):
            lines.extend([
                f'  <group name="{side}_arm">',
                f'    <chain base_link="{side}_arm_base_link" tip_link="{side}_tcp_link"/>',
                "  </group>",
                f'  <group name="{side}_gripper">',
                f'    <joint name="{side}_gripper_joint"/>',
                "  </group>",
                f'  <end_effector name="{side}_ee" parent_link="{side}_gripper_link" group="{side}_gripper" parent_group="{side}_arm"/>',
                f'  <group_state name="home" group="{side}_arm">',
                f'    <joint name="{side}_shoulder_pan_joint" value="0.0"/>',
                f'    <joint name="{side}_shoulder_lift_joint" value="-0.69813"/>',
                f'    <joint name="{side}_elbow_flex_joint" value="1.04720"/>',
                f'    <joint name="{side}_wrist_flex_joint" value="0.43633"/>',
                f'    <joint name="{side}_wrist_yaw_joint" value="0.0"/>',
                f'    <joint name="{side}_wrist_roll_joint" value="0.0"/>',
                "  </group_state>",
            ])
        lines.extend([
            '  <group name="dual_arms">',
            '    <group name="left_arm"/>',
            '    <group name="right_arm"/>',
            "  </group>",
        ])
    seen: set[tuple[str, str]] = set()
    for a, b in adjacent_pairs:
        pair = (a, b) if a < b else (b, a)
        if pair not in seen:
            seen.add(pair)
            lines.append(f'  <disable_collisions link1="{pair[0]}" link2="{pair[1]}" reason="Adjacent"/>')
    lines.extend(["</robot>", ""])
    return "\n".join(lines)


def build_desktop(head_variant: str) -> tuple[str, str]:
    name = f"cotbot_desktop_{head_variant}"
    h_desc = 'ESP32-P4 4.3" LCD' if head_variant == "mcu" else 'Arduino UNO Q 5" Stereo'
    ledger = f"""
  robot: {name} (CotBot v02.00 Hybrid Core Desktop + {h_desc}, 2-DOF)
  author: Mandeep Singh Bhatia (Founder, sci.engineer) | license: Apache-2.0
  units: m, kg, rad | frames: REP-103 (+X forward, +Y left, +Z up)
  joints: head_pan_joint (+Z, +-135 deg hybrid stop), head_tilt_joint (-Y, -60..+35 deg)
"""
    rb = RobotBuilder(name, ledger)
    rb.add_empty_link("base_footprint")
    rb.add_link(
        "torso_hybrid_base_link",
        mass=1.65,
        inertia=box_inertia(1.65, 0.220, 0.240, 0.117),
        com_xyz=(0.0, 0.0, 0.058),
        visuals=[
            ((0.0, 0.0, 0.0095), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.019), "cotbot_dark_grey"),
            ((0.0, 0.0, 0.068), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.098), "cotbot_birch_panel"),
            ((0.0, 0.112, 0.068), (0.0, 0.0, 0.0), fmt_box(0.220, 0.018, 0.098), "cotbot_shell_white"),
            ((0.0, -0.112, 0.068), (0.0, 0.0, 0.0), fmt_box(0.220, 0.018, 0.098), "cotbot_shell_white"),
        ],
        collisions=[((0.0, 0.0, 0.0585), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.117))],
    )
    rb.add_fixed_joint("base_footprint_joint", "base_footprint", "torso_hybrid_base_link", xyz=(0.0, 0.0, 0.0))
    add_head_and_yoke(rb, "torso_hybrid_base_link", base_z0=0.019, head_variant=head_variant)
    urdf = rb.render_urdf("$(find cotbot_gazebo)/config/controllers_desktop.yaml")
    srdf = write_srdf(name, "ard_head_link" if head_variant == "ard" else "mcu_head_link", False, False, rb.adjacent_pairs)
    return urdf, srdf


def build_tabletop_am200() -> tuple[str, str]:
    name = "cotbot_tabletop_am200_ard"
    ledger = """
  robot: cotbot_tabletop_am200_ard (CotBot v02.00 Single-Plate 600x330 Tabletop + Dual AM-ARM200 + ard-mod, 16-DOF)
  author: Mandeep Singh Bhatia (Founder, sci.engineer) | license: Apache-2.0
  units: m, kg, rad | frames: REP-103 (+X forward, +Y left, +Z up)
  dimensions from: build123d/dual-arm-robot/tabletop_am200.py, am200_params.py
  arms: 2x AM-ARM200 (6+1 DOF each) mounted at X=+0.066, Y=+-0.215, Z=0.128 m (+105 mm bolted towers)
"""
    rb = RobotBuilder(name, ledger)
    rb.add_empty_link("base_footprint")
    rb.add_link(
        "torso_tabletop_link",
        mass=8.2,
        inertia=box_inertia(8.2, 0.330, 0.600, 0.297),
        com_xyz=(0.010, 0.0, 0.110),
        visuals=[
            ((0.010, 0.0, 0.0205), (0.0, 0.0, 0.0), fmt_box(0.330, 0.600, 0.005), "cotbot_alu"),
            ((0.0, 0.0, 0.045), (0.0, 0.0, 0.0), fmt_box(0.247, 0.240, 0.044), "cotbot_dark_grey"),
            ((0.0, 0.0, 0.106), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.078), "cotbot_birch_panel"),
            ((0.0, 0.0, 0.172), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.054), "cotbot_dark_grey"),
            ((0.0, 0.0, 0.248), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.098), "cotbot_shell_white"),
            # Bolted +105 mm L/R arm pedestal towers
            ((0.055, 0.215, 0.0755), (0.0, 0.0, 0.0), fmt_box(0.190, 0.176, 0.105), "cotbot_alu"),
            ((0.055, -0.215, 0.0755), (0.0, 0.0, 0.0), fmt_box(0.190, 0.176, 0.105), "cotbot_alu"),
        ],
        collisions=[
            ((0.010, 0.0, 0.012), (0.0, 0.0, 0.0), fmt_box(0.330, 0.600, 0.023)),
            ((0.0, 0.0, 0.160), (0.0, 0.0, 0.0), fmt_box(0.247, 0.240, 0.274)),
        ],
    )
    rb.add_fixed_joint("base_footprint_joint", "base_footprint", "torso_tabletop_link", xyz=(0.0, 0.0, 0.0))
    add_am200_arm(rb, "left", "torso_tabletop_link", mount_xyz=(0.066, 0.215, 0.128))
    add_am200_arm(rb, "right", "torso_tabletop_link", mount_xyz=(0.066, -0.215, 0.128))
    add_head_and_yoke(rb, "torso_tabletop_link", base_z0=0.199, head_variant="ard")
    urdf = rb.render_urdf("$(find cotbot_gazebo)/config/controllers_tabletop_am200.yaml")
    srdf = write_srdf(name, "ard_head_link", True, False, rb.adjacent_pairs)
    return urdf, srdf


def build_mobile_am200() -> tuple[str, str]:
    name = "cotbot_mobile_am200_ard"
    ledger = """
  robot: cotbot_mobile_am200_ard (CotBot v02.00 2-Deck BLDC Hub Diff-Drive + NEMA 23 TR12x2 Scissor Lift + Dual AM-ARM200 + ard-mod, 19-DOF)
  author: Mandeep Singh Bhatia (Founder, sci.engineer) | license: Apache-2.0
  units: m, kg, rad | frames: REP-103 (+X forward, +Y left, +Z up)
  dimensions from: build123d/mobility-base/mobility_params.py, mobile_cotbot_assembly.py, am200_params.py
  drivetrain: Compliant Rocker Mid-Axle BLDC Hub Diff-Drive (WHEEL_R=0.0825 m, TRACK_W=0.544 m, 4x 608-2RS pivots, 10 mm metal hub clamps, 4x Ø75 mm casters)
  scissor_lift_joint: prismatic +Z, 0.000..0.355 m (bed PlatZ=0.4757 m -> desk +0.050 -> kitchen +0.150 -> high_shelf +0.355 m)
  sensor_mezzanine: open 60 mm gallery (Z=0.170..0.230 m) on 6x outboard/middle 2020 pillars w/ user sensor mount frame (NOT in BOM)
"""
    rb = RobotBuilder(name, ledger)
    rb.add_empty_link("base_footprint")
    rb.add_link(
        "mobility_base_link",
        mass=20.5,
        inertia=box_inertia(20.5, 0.480, 0.480, 0.195),
        com_xyz=(-0.045, 0.0, 0.125),
        visuals=[
            ((0.0, 0.0, 0.0425), (0.0, 0.0, 0.0), fmt_box(0.480, 0.480, 0.005), "cotbot_alu"),
            ((0.0, 0.0, 0.1675), (0.0, 0.0, 0.0), fmt_box(0.480, 0.480, 0.005), "cotbot_alu"),
            ((0.0, 0.0, 0.2325), (0.0, 0.0, 0.0), fmt_box(0.480, 0.480, 0.005), "cotbot_alu"),
            ((-0.102, 0.0, 0.102), (0.0, 0.0, 0.0), fmt_box(0.210, 0.146, 0.112), "cotbot_dark_grey"),
            # 4x corner swivel caster visual pillars (Z=0..0.095)
            ((0.208, 0.198, 0.0475), (0.0, 0.0, 0.0), fmt_cyl(0.0375, 0.095), "cotbot_tire_grey"),
            ((0.208, -0.198, 0.0475), (0.0, 0.0, 0.0), fmt_cyl(0.0375, 0.095), "cotbot_tire_grey"),
            ((-0.208, 0.198, 0.0475), (0.0, 0.0, 0.0), fmt_cyl(0.0375, 0.095), "cotbot_tire_grey"),
            ((-0.208, -0.198, 0.0475), (0.0, 0.0, 0.0), fmt_cyl(0.0375, 0.095), "cotbot_tire_grey"),
            # 6x 60 mm European 2020 sensor-mezzanine pillars (4 outboard @ ±0.125, ±0.218 + 2 middle @ 0, ±0.136)
            ((0.125, 0.218, 0.200), (0.0, 0.0, 0.0), fmt_box(0.020, 0.020, 0.060), "cotbot_alu"),
            ((0.125, -0.218, 0.200), (0.0, 0.0, 0.0), fmt_box(0.020, 0.020, 0.060), "cotbot_alu"),
            ((-0.125, 0.218, 0.200), (0.0, 0.0, 0.0), fmt_box(0.020, 0.020, 0.060), "cotbot_alu"),
            ((-0.125, -0.218, 0.200), (0.0, 0.0, 0.0), fmt_box(0.020, 0.020, 0.060), "cotbot_alu"),
            ((0.0, 0.136, 0.200), (0.0, 0.0, 0.0), fmt_box(0.020, 0.020, 0.060), "cotbot_alu"),
            ((0.0, -0.136, 0.200), (0.0, 0.0, 0.0), fmt_box(0.020, 0.020, 0.060), "cotbot_alu"),
            # Rear-left E-Stop mushroom
            ((-0.242, 0.135, 0.133), (0.0, math.pi / 2.0, 0.0), fmt_cyl(0.020, 0.020), "cotbot_estop_red"),
        ],
        collisions=[
            ((0.0, 0.0, 0.1375), (0.0, 0.0, 0.0), fmt_box(0.480, 0.480, 0.195)),
            ((0.208, 0.198, 0.020), (0.0, 0.0, 0.0), fmt_cyl(0.035, 0.040)),
            ((0.208, -0.198, 0.020), (0.0, 0.0, 0.0), fmt_cyl(0.035, 0.040)),
            ((-0.208, 0.198, 0.020), (0.0, 0.0, 0.0), fmt_cyl(0.035, 0.040)),
            ((-0.208, -0.198, 0.020), (0.0, 0.0, 0.0), fmt_cyl(0.035, 0.040)),
        ],
    )
    rb.add_fixed_joint("base_footprint_joint", "base_footprint", "mobility_base_link", xyz=(0.0, 0.0, 0.0))

    # Optional user-supplied sensor mount frame inside open 60 mm Sensor Mezzanine (Z=0.1705 m)
    rb.add_empty_link("sensor_mezzanine_mount_link")
    rb.add_fixed_joint("sensor_mezzanine_mount_joint", "mobility_base_link", "sensor_mezzanine_mount_link", xyz=(0.196, 0.0, 0.1705))

    # Left & Right Ø165 x 48 mm 24 V BLDC Hub Motor Wheels (TRACK_W = 0.544 m -> Y = +-0.272 m)
    for side, sy in (("left", 0.272), ("right", -0.272)):
        wlink = f"{side}_wheel_link"
        rb.add_link(
            wlink,
            mass=2.60,
            inertia=cyl_inertia_y(2.60, 0.0825, 0.048),
            com_xyz=(0.0, 0.0, 0.0),
            visuals=[((0.0, 0.0, 0.0), (math.pi / 2.0, 0.0, 0.0), fmt_cyl(0.0825, 0.048), "cotbot_tire_grey")],
            collisions=[((0.0, 0.0, 0.0), (math.pi / 2.0, 0.0, 0.0), fmt_cyl(0.0825, 0.048))],
        )
        rb.add_moving_joint(
            f"{side}_wheel_joint", "continuous", "mobility_base_link", wlink,
            xyz=(0.0, sy, 0.0825), axis=(0, 1, 0),
            effort=12.0, velocity=18.0, cmd_interface="velocity",
        )

    # Motorized Double-X Scissor Lift Platform (Plat Z_min = 0.4757 m + 0..0.355 m prismatic lift!)
    # Carries plinth_mobility (44) + Bat#2 (86) + Bat#1 (86) + DCDC (78) + SBC (90) + Core (98) = 482 mm
    rb.add_link(
        "scissor_platform_link",
        mass=17.5,
        inertia=box_inertia(17.5, 0.390, 0.480, 0.540),
        com_xyz=(0.0, 0.0, 0.240),
        visuals=[
            ((0.0, 0.0, -0.0025), (0.0, 0.0, 0.0), fmt_box(0.390, 0.480, 0.005), "cotbot_alu"),
            ((0.0, 0.0, 0.022), (0.0, 0.0, 0.0), fmt_box(0.247, 0.240, 0.044), "cotbot_dark_grey"),
            ((0.0, 0.0, 0.290), (0.0, 0.0, 0.0), fmt_box(0.220, 0.240, 0.492), "cotbot_birch_panel"),
            # Elevated +210 mm bolted cross-braced Arm Wing Pedestal Towers
            ((0.055, 0.215, 0.105), (0.0, 0.0, 0.0), fmt_box(0.190, 0.176, 0.210), "cotbot_alu"),
            ((0.055, -0.215, 0.105), (0.0, 0.0, 0.0), fmt_box(0.190, 0.176, 0.210), "cotbot_alu"),
        ],
        collisions=[
            ((0.0, 0.0, -0.0025), (0.0, 0.0, 0.0), fmt_box(0.390, 0.480, 0.005)),
            ((0.0, 0.0, 0.268), (0.0, 0.0, 0.0), fmt_box(0.247, 0.240, 0.536)),
        ],
    )
    rb.add_moving_joint(
        "scissor_lift_joint", "prismatic", "mobility_base_link", "scissor_platform_link",
        xyz=(0.0, 0.0, 0.4757), axis=(0, 0, 1),
        lower=0.0, upper=0.355, effort=450.0, velocity=0.015, damping=40.0, friction=10.0,
    )

    add_am200_arm(rb, "left", "scissor_platform_link", mount_xyz=(0.066, 0.215, 0.210))
    add_am200_arm(rb, "right", "scissor_platform_link", mount_xyz=(0.066, -0.215, 0.210))
    add_head_and_yoke(rb, "scissor_platform_link", base_z0=0.438, head_variant="ard")

    urdf = rb.render_urdf("$(find cotbot_gazebo)/config/controllers_mobile_am200.yaml")
    srdf = write_srdf(name, "ard_head_link", True, True, rb.adjacent_pairs)
    return urdf, srdf


def main() -> None:
    URDF_OUT.mkdir(parents=True, exist_ok=True)
    configs = [
        ("cotbot_desktop_ard", lambda: build_desktop("ard")),
        ("cotbot_tabletop_am200_ard", build_tabletop_am200),
        ("cotbot_mobile_am200_ard", build_mobile_am200),
    ]
    for name, fn in configs:
        u_xml, s_xml = fn()
        (URDF_OUT / f"{name}.urdf").write_text(u_xml, encoding="utf-8")
        (SRDF_OUT / f"{name}.srdf").write_text(s_xml, encoding="utf-8")
        print(f"wrote urdf/{name}.urdf & urdf/{name}.srdf")


if __name__ == "__main__":
    main()
