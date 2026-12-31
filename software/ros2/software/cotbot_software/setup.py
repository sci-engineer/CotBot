# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
from glob import glob
import os
from setuptools import find_packages, setup

package_name = "cotbot_software"

setup(
    name=package_name,
    version="0.2.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.py")),
        (os.path.join("share", package_name, "config"), glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Mandeep Singh Bhatia (sci.engineer)",
    maintainer_email="info@sci.engineer",
    description="High-level ROS 2 HRI, teleop, bimanual demo, and Nav2 software for CotBot v02.00.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "teleop_manager_node = cotbot_software.teleop_manager_node:main",
            "hri_behavior_node = cotbot_software.hri_behavior_node:main",
            "bimanual_demo_node = cotbot_software.bimanual_demo_node:main",
        ],
    },
)
