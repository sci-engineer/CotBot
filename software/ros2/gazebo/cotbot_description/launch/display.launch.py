# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Launch RViz2 + robot_state_publisher + joint_state_publisher_gui for CotBot."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

VALID_ROBOTS = (
    "cotbot_desktop_ard",
    "cotbot_tabletop_arms_ard",
)


def _setup(context):
    robot = LaunchConfiguration("robot").perform(context)
    if robot not in VALID_ROBOTS:
        raise ValueError(f"Unknown robot '{robot}'; expected one of {VALID_ROBOTS}")
    pkg = Path(get_package_share_directory("cotbot_description"))
    urdf_text = (pkg / "urdf" / f"{robot}.urdf").read_text(encoding="utf-8")
    rviz_cfg = str(pkg / "config" / "cotbot_view.rviz")

    return [
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": urdf_text}],
            output="screen",
        ),
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            output="screen",
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", rviz_cfg],
            output="screen",
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "robot",
            default_value="cotbot_tabletop_arms_ard",
            description="CotBot configuration: " + " | ".join(VALID_ROBOTS),
        ),
        OpaqueFunction(function=_setup),
    ])
