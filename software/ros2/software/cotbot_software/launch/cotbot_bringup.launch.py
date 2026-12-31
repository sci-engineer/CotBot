# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Master open-source CotBot ROS 2 bring-up (works identically for Gazebo Sim & real hardware).

Examples:
  # 1. Modular desktop CotBot + Arduino UNO Q stereo head in Gazebo
  ros2 launch cotbot_software cotbot_bringup.launch.py robot:=cotbot_desktop_ard use_sim:=true

  # 2. Fixed-base tabletop dual-arm LeRobot + Arduino UNO Q stereo head in Gazebo
  ros2 launch cotbot_software cotbot_bringup.launch.py robot:=cotbot_tabletop_arms_ard use_sim:=true

  # 3. Same command on REAL hardware (switch use_sim:=false):
  ros2 launch cotbot_software cotbot_bringup.launch.py robot:=cotbot_tabletop_arms_ard use_sim:=false
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _setup(context):
    robot = LaunchConfiguration("robot").perform(context)
    use_sim = LaunchConfiguration("use_sim").perform(context).lower() in ("true", "1", "yes")
    enable_teleop = LaunchConfiguration("enable_teleop").perform(context).lower() in ("true", "1", "yes")
    enable_hri = LaunchConfiguration("enable_hri").perform(context).lower() in ("true", "1", "yes")
    headless = LaunchConfiguration("headless").perform(context)
    rviz = LaunchConfiguration("rviz").perform(context)
    mock_hardware = LaunchConfiguration("mock_hardware").perform(context)
    head_url = LaunchConfiguration("head_url").perform(context)

    actions = []
    if use_sim:
        gz_pkg = Path(get_package_share_directory("cotbot_gazebo"))
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(str(gz_pkg / "launch" / "gazebo.launch.py")),
                launch_arguments={"robot": robot, "headless": headless, "rviz": rviz}.items(),
            )
        )
    else:
        drv_pkg = Path(get_package_share_directory("cotbot_drivers"))
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(str(drv_pkg / "launch" / "bringup_drivers.launch.py")),
                launch_arguments={
                    "robot": robot,
                    "mock_hardware": mock_hardware,
                    "head_url": head_url,
                }.items(),
            )
        )

    if enable_teleop:
        actions.append(
            Node(
                package="cotbot_software",
                executable="teleop_manager_node",
                parameters=[{"use_sim_time": use_sim}],
                output="screen",
            )
        )

    if enable_hri:
        actions.append(
            Node(
                package="cotbot_software",
                executable="hri_behavior_node",
                parameters=[{"use_sim_time": use_sim}],
                output="screen",
            )
        )

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("robot", default_value="cotbot_tabletop_arms_ard"),
        DeclareLaunchArgument("use_sim", default_value="true"),
        DeclareLaunchArgument("enable_teleop", default_value="true"),
        DeclareLaunchArgument("enable_hri", default_value="true"),
        DeclareLaunchArgument("headless", default_value="false"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("mock_hardware", default_value="false"),
        DeclareLaunchArgument("head_url", default_value="http://192.168.7.2:8080"),
        OpaqueFunction(function=_setup),
    ])
