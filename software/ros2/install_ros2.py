#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
"""Cross-platform Python installer for CotBot ROS 2 + Gazebo Sim workspace.

Supports:
  - Ubuntu 24.04 (ROS 2 Jazzy + Gazebo Harmonic) — recommended desktop & RPi 5
  - Ubuntu 22.04 (ROS 2 Humble + Gazebo Fortress/Harmonic) — NVIDIA Jetson / legacy LTS
  - Headless SBC install (--no-gazebo) for on-robot Raspberry Pi 5 / VENTUNO Q / Jetson
  - Optional Nav2 (--nav2) and MoveIt 2 (--moveit) stacks
  - Non-destructive preview (--dry-run) to inspect every command before running

Examples:
  # Preview full desktop + Gazebo Sim + Nav2 installation:
  python3 ros2/install_ros2.py --dry-run --nav2

  # Full desktop Gazebo Sim install (auto-detects Ubuntu 22.04 Humble vs 24.04 Jazzy):
  python3 ros2/install_ros2.py --nav2 --moveit --yes

  # Lightweight on-robot SBC hardware driver install (no Gazebo GUI):
  python3 ros2/install_ros2.py --no-gazebo --yes

  # Build workspace only when ROS 2 & Gazebo are already installed:
  python3 ros2/install_ros2.py --skip-apt
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
ROS2_ROOT = Path(__file__).resolve().parent
HOST_SW_DIR = REPO_ROOT / "host-software"

UBUNTU_TO_DISTRO = {
    "noble": "jazzy",
    "jammy": "humble",
}


def detect_os_info() -> dict[str, str]:
    info = {
        "system": platform.system(),
        "arch": platform.machine(),
        "id": "",
        "codename": "",
        "pretty": platform.platform(),
    }
    os_release = Path("/etc/os-release")
    if os_release.is_file():
        for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip().strip('"')
            if k == "ID":
                info["id"] = v.lower()
            elif k in ("VERSION_CODENAME", "UBUNTU_CODENAME") and not info["codename"]:
                info["codename"] = v.lower()
            elif k == "PRETTY_NAME":
                info["pretty"] = v
    return info


def resolve_distro(requested: str, os_info: dict[str, str]) -> str:
    if requested != "auto":
        return requested
    codename = os_info.get("codename", "")
    if codename in UBUNTU_TO_DISTRO:
        return UBUNTU_TO_DISTRO[codename]
    # Check if an existing ROS 2 distro is already installed in /opt/ros
    opt_ros = Path("/opt/ros")
    if opt_ros.is_dir():
        for candidate in ("jazzy", "humble", "kilted", "iron"):
            if (opt_ros / candidate / "setup.bash").is_file():
                return candidate
    return "jazzy"


def run_cmd(cmd: list[str] | str, *, dry_run: bool, shell: bool = False, cwd: Path | None = None) -> None:
    printable = cmd if isinstance(cmd, str) else " ".join(shlex.quote(c) for c in cmd)
    prefix = "[DRY-RUN] " if dry_run else "[RUN] "
    loc = f" (cwd={cwd})" if cwd else ""
    print(f"{prefix}{printable}{loc}")
    if dry_run:
        return
    subprocess.run(cmd, shell=shell, cwd=str(cwd) if cwd else None, check=True)


def build_apt_package_list(distro: str, *, include_gazebo: bool, include_nav2: bool, include_moveit: bool) -> list[str]:
    pkgs = [
        f"ros-{distro}-desktop" if include_gazebo else f"ros-{distro}-ros-base",
        f"ros-{distro}-robot-state-publisher",
        f"ros-{distro}-joint-state-publisher",
        f"ros-{distro}-xacro",
        f"ros-{distro}-tf2-ros",
        f"ros-{distro}-ros2-control",
        f"ros-{distro}-ros2-controllers",
        "python3-colcon-common-extensions",
        "python3-rosdep",
        "python3-pip",
        "python3-yaml",
        "python3-serial",
        "python3-can",
    ]
    if include_gazebo:
        pkgs.extend([
            f"ros-{distro}-joint-state-publisher-gui",
            f"ros-{distro}-ros-gz",
            f"ros-{distro}-gz-ros2-control",
        ])
    if include_nav2:
        pkgs.extend([
            f"ros-{distro}-navigation2",
            f"ros-{distro}-nav2-bringup",
            f"ros-{distro}-slam-toolbox",
        ])
    if include_moveit:
        pkgs.append(f"ros-{distro}-moveit")
    return pkgs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install ROS 2, Gazebo Sim, and build the CotBot ROS 2 workspace.")
    parser.add_argument("--distro", choices=("auto", "jazzy", "humble"), default="auto", help="ROS 2 distribution")
    parser.add_argument("--no-gazebo", action="store_true", help="Skip Gazebo Sim & GUI packages (for headless SBCs)")
    parser.add_argument("--nav2", action="store_true", help="Optionally install Nav2 & slam_toolbox for future mobility extensions")
    parser.add_argument("--moveit", action="store_true", help="Install MoveIt 2 for dual SO-101 arm motion planning")
    parser.add_argument("--skip-apt", action="store_true", help="Skip apt ROS 2 installation (only install SDK + colcon build)")
    parser.add_argument("--skip-host-sdk", action="store_true", help="Skip pip editable install of host-software/ SDK")
    parser.add_argument("--regenerate-urdf", action="store_true", help="Regenerate URDF/SRDF files from CAD script before build")
    parser.add_argument("--workspace", type=Path, default=ROS2_ROOT / "build_ws", help="Directory for colcon build/install/log")
    parser.add_argument("--yes", "-y", action="store_true", help="Pass -y to apt-get commands")
    parser.add_argument("--dry-run", action="store_true", help="Print all commands without executing them")
    args = parser.parse_args(argv)

    os_info = detect_os_info()
    distro = resolve_distro(args.distro, os_info)
    include_gazebo = not args.no_gazebo

    print("=" * 72)
    print("CotBot ROS 2 + Gazebo Sim Installer")
    print("=" * 72)
    print(f"  Host OS        : {os_info['pretty']} ({os_info['arch']})")
    print(f"  ROS 2 Distro   : {distro}")
    print(f"  Gazebo Sim     : {'enabled' if include_gazebo else 'skipped (--no-gazebo)'}")
    print(f"  Nav2 / MoveIt2 : nav2={args.nav2}, moveit={args.moveit}")
    print(f"  Package Root   : {ROS2_ROOT}")
    print(f"  Build Dir      : {args.workspace}")
    print(f"  Dry-Run        : {args.dry_run}")
    print("=" * 72)

    if os_info["system"] != "Linux":
        print(
            "\nNative apt installation is supported on Ubuntu Linux (22.04/24.04).\n"
            "On macOS / Windows, run this script inside Ubuntu WSL2 or Docker:\n"
            f"  docker run -it --rm -v {REPO_ROOT}:/ws osrf/ros:{distro}-desktop bash\n"
            "  python3 /ws/ros2/install_ros2.py --skip-apt\n"
        )
        return 0 if args.dry_run else 2

    if not args.skip_apt:
        if os_info["id"] not in ("ubuntu", "debian") and not args.dry_run:
            print(
                f"Detected non-Ubuntu distro '{os_info['id']}'. Re-run with --skip-apt after installing "
                f"ROS 2 {distro} via your system package manager or Robostack/Conda."
            )
            return 2

        sudo = [] if os.geteuid() == 0 else ["sudo"]
        apt_y = ["-y"] if args.yes else []

        # Step 1: Configure official ROS 2 apt repository if not yet configured
        ros_list = Path("/etc/apt/sources.list.d/ros2.list")
        if not ros_list.is_file():
            run_cmd([*sudo, "apt-get", "update"], dry_run=args.dry_run)
            run_cmd([*sudo, "apt-get", "install", *apt_y, "curl", "gnupg", "lsb-release", "software-properties-common"], dry_run=args.dry_run)
            run_cmd(
                f"{'sudo ' if sudo else ''}curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key "
                "-o /usr/share/keyrings/ros-archive-keyring.gpg",
                dry_run=args.dry_run,
                shell=True,
            )
            codename = os_info["codename"] or ("noble" if distro == "jazzy" else "jammy")
            repo_line = (
                f"deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] "
                f"http://packages.ros.org/ros2/ubuntu {codename} main"
            )
            run_cmd(
                f'echo "{repo_line}" | {"sudo " if sudo else ""}tee /etc/apt/sources.list.d/ros2.list > /dev/null',
                dry_run=args.dry_run,
                shell=True,
            )

        # Step 2: Install ROS 2, Gazebo Sim, ros2_control, and optional Nav2/MoveIt2
        apt_pkgs = build_apt_package_list(
            distro,
            include_gazebo=include_gazebo,
            include_nav2=args.nav2,
            include_moveit=args.moveit,
        )
        run_cmd([*sudo, "apt-get", "update"], dry_run=args.dry_run)
        run_cmd([*sudo, "apt-get", "install", *apt_y, *apt_pkgs], dry_run=args.dry_run)

        # Step 3: Initialize rosdep if needed
        if not Path("/etc/ros/rosdep/sources.list.d/20-default.list").is_file():
            run_cmd([*sudo, "rosdep", "init"], dry_run=args.dry_run)
        run_cmd(["rosdep", "update"], dry_run=args.dry_run)

    # Step 4: Optionally regenerate CAD-exact URDF + SRDF models
    if args.regenerate_urdf:
        gen_script = ROS2_ROOT / "gazebo" / "cotbot_description" / "scripts" / "generate_urdfs.py"
        run_cmd([sys.executable, str(gen_script)], dry_run=args.dry_run)

    # Step 5: Install CotBot host-software Python SDK so cotbot_head_driver can import cotbot_host
    if not args.skip_host_sdk and HOST_SW_DIR.is_dir():
        pip_cmd = [sys.executable, "-m", "pip", "install", "--break-system-packages", "-e", str(HOST_SW_DIR)]
        run_cmd(pip_cmd, dry_run=args.dry_run)

    # Step 6: Build all nested CotBot ROS 2 packages under ros2/{gazebo,drivers,software} via colcon
    ws = args.workspace.resolve()
    if not args.dry_run:
        ws.mkdir(parents=True, exist_ok=True)
    ros_setup = f"/opt/ros/{distro}/setup.bash"
    if not args.dry_run and not Path(ros_setup).is_file():
        print(f"ERROR: {ros_setup} not found. Re-run without --skip-apt or specify --distro.")
        return 1

    if shutil.which("rosdep") or args.dry_run:
        run_cmd(
            f"bash -c 'source {shlex.quote(ros_setup)} && "
            f"rosdep install --from-paths {shlex.quote(str(ROS2_ROOT))} --ignore-src -r -y'",
            dry_run=args.dry_run,
            shell=True,
        )

    run_cmd(
        f"bash -c 'source {shlex.quote(ros_setup)} && "
        f"colcon build --symlink-install --base-paths {shlex.quote(str(ROS2_ROOT))}'",
        dry_run=args.dry_run,
        shell=True,
        cwd=ws,
    )

    install_setup = ws / "install" / "setup.bash"
    print("\n" + "=" * 72)
    print("CotBot ROS 2 workspace is ready!")
    print("=" * 72)
    print("Source the workspace in each terminal:")
    print(f"  source {ros_setup}")
    print(f"  source {install_setup}")
    print("\nLaunch either CotBot configuration in Gazebo Sim:")
    print("  1) Modular Desktop CotBot + Arduino UNO Q Stereo Head (2-DOF):")
    print("     ros2 launch cotbot_software cotbot_bringup.launch.py robot:=cotbot_desktop_ard use_sim:=true")
    print("  2) Fixed-Base Tabletop CotBot + Dual LeRobot SO-101 Arms (14-DOF):")
    print("     ros2 launch cotbot_software cotbot_bringup.launch.py robot:=cotbot_tabletop_arms_ard use_sim:=true")
    print("\nOr switch to REAL hardware with the exact same command:")
    print("     ros2 launch cotbot_software cotbot_bringup.launch.py robot:=cotbot_tabletop_arms_ard use_sim:=false")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
