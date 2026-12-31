# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Launch Gazebo Sim + CotBot URDF + ros_gz_bridge + matching ros2_control controllers.

Usage:
    ros2 launch cotbot_gazebo gazebo.launch.py robot:=cotbot_desktop_ard
    ros2 launch cotbot_gazebo gazebo.launch.py robot:=cotbot_tabletop_arms_ard
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

ROBOT_CONTROLLERS: dict[str, list[str]] = {
    "cotbot_desktop_ard": [
        "joint_state_broadcaster",
        "head_controller",
    ],
    "cotbot_tabletop_arms_ard": [
        "joint_state_broadcaster",
        "head_controller",
        "left_arm_controller",
        "right_arm_controller",
        "left_gripper_controller",
        "right_gripper_controller",
    ],
}


def _launch_setup(context):
    robot = LaunchConfiguration("robot").perform(context)
    if robot not in ROBOT_CONTROLLERS:
        raise ValueError(f"Unknown robot '{robot}'; expected one of {tuple(ROBOT_CONTROLLERS)}")

    world_arg = LaunchConfiguration("world").perform(context)
    headless = LaunchConfiguration("headless").perform(context).lower() in ("true", "1", "yes")
    use_rviz = LaunchConfiguration("rviz").perform(context).lower() in ("true", "1", "yes")
    x = LaunchConfiguration("x").perform(context)
    y = LaunchConfiguration("y").perform(context)
    z = LaunchConfiguration("z").perform(context)
    yaw = LaunchConfiguration("yaw").perform(context)

    desc_pkg = Path(get_package_share_directory("cotbot_description"))
    gz_pkg = Path(get_package_share_directory("cotbot_gazebo"))
    ros_gz_sim_pkg = Path(get_package_share_directory("ros_gz_sim"))

    world_path = Path(world_arg) if Path(world_arg).is_file() else (gz_pkg / "worlds" / world_arg)
    urdf_text = (desc_pkg / "urdf" / f"{robot}.urdf").read_text(encoding="utf-8")
    # Expand $(find cotbot_gazebo) cleanly without requiring xacro at launch time
    urdf_text = urdf_text.replace("$(find cotbot_gazebo)", str(gz_pkg))

    gz_args = f"-r {'-s ' if headless else ''}{world_path}"

    actions = [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(ros_gz_sim_pkg / "launch" / "gz_sim.launch.py")),
            launch_arguments={"gz_args": gz_args}.items(),
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": urdf_text, "use_sim_time": True}],
            output="screen",
        ),
        Node(
            package="ros_gz_sim",
            executable="create",
            arguments=[
                "-name", robot,
                "-topic", "robot_description",
                "-x", x,
                "-y", y,
                "-z", z,
                "-Y", yaw,
            ],
            output="screen",
        ),
        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            parameters=[{"config_file": str(gz_pkg / "config" / "gz_bridge.yaml"), "use_sim_time": True}],
            output="screen",
        ),
    ]

    # Spawn matching ros2_control controllers shortly after entity creation
    spawners = [
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=[ctrl, "--controller-manager", "/controller_manager"],
            output="screen",
        )
        for ctrl in ROBOT_CONTROLLERS[robot]
    ]
    actions.append(TimerAction(period=3.0, actions=spawners))

    if use_rviz:
        actions.append(
            Node(
                package="rviz2",
                executable="rviz2",
                arguments=["-d", str(desc_pkg / "config" / "cotbot_view.rviz")],
                parameters=[{"use_sim_time": True}],
                output="screen",
            )
        )

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "robot",
            default_value="cotbot_tabletop_arms_ard",
            description="CotBot config: " + " | ".join(ROBOT_CONTROLLERS),
        ),
        DeclareLaunchArgument(
            "world",
            default_value="cotbot_hri_lab.sdf",
            description="World filename in cotbot_gazebo/worlds or absolute path",
        ),
        DeclareLaunchArgument("headless", default_value="false", description="Run gz sim server-only (-s)"),
        DeclareLaunchArgument("rviz", default_value="true", description="Launch RViz2 alongside Gazebo"),
        DeclareLaunchArgument("x", default_value="0.0", description="Spawn X (m)"),
        DeclareLaunchArgument("y", default_value="0.0", description="Spawn Y (m)"),
        DeclareLaunchArgument("z", default_value="0.01", description="Spawn Z (m); set 0.75 to place tabletop on workbench"),
        DeclareLaunchArgument("yaw", default_value="0.0", description="Spawn yaw (rad)"),
        OpaqueFunction(function=_launch_setup),
    ])
