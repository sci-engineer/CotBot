# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Launch CotBot real hardware drivers (or mock_hardware loopback).

Usage:
    ros2 launch cotbot_drivers bringup_drivers.launch.py robot:=cotbot_desktop_ard head_url:=http://192.168.7.2:8080
    ros2 launch cotbot_drivers bringup_drivers.launch.py robot:=cotbot_tabletop_arms_ard mock_hardware:=true
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

CONFIG_FLAGS = {
    "cotbot_desktop_ard": {"head": True, "arms": False},
    "cotbot_tabletop_arms_ard": {"head": True, "arms": True},
}


def _setup(context):
    robot = LaunchConfiguration("robot").perform(context)
    if robot not in CONFIG_FLAGS:
        raise ValueError(f"Unknown robot '{robot}'; expected one of {tuple(CONFIG_FLAGS)}")
    flags = CONFIG_FLAGS[robot]

    mock = LaunchConfiguration("mock_hardware").perform(context).lower() in ("true", "1", "yes")
    head_url = LaunchConfiguration("head_url").perform(context)
    token = LaunchConfiguration("token").perform(context)

    desc_pkg = Path(get_package_share_directory("cotbot_description"))
    drv_pkg = Path(get_package_share_directory("cotbot_drivers"))
    urdf_text = (desc_pkg / "urdf" / f"{robot}.urdf").read_text(encoding="utf-8")
    cfg_yaml = str(drv_pkg / "config" / "drivers_default.yaml")

    nodes = [
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": urdf_text}],
            output="screen",
        )
    ]

    if flags["head"]:
        nodes.append(
            Node(
                package="cotbot_drivers",
                executable="head_driver_node",
                parameters=[cfg_yaml, {"head_url": head_url, "token": token, "mock_hardware": mock}],
                output="screen",
            )
        )
    if flags["arms"]:
        nodes.append(
            Node(
                package="cotbot_drivers",
                executable="dual_arm_driver_node",
                parameters=[cfg_yaml, {"mock_hardware": mock}],
                output="screen",
            )
        )
    return nodes


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("robot", default_value="cotbot_tabletop_arms_ard"),
        DeclareLaunchArgument("mock_hardware", default_value="false"),
        DeclareLaunchArgument("head_url", default_value="http://192.168.7.2:8080"),
        DeclareLaunchArgument("token", default_value=""),
        OpaqueFunction(function=_setup),
    ])
