# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025-2026 Mandeep Singh Bhatia / sci.engineer™
from glob import glob
import os
from setuptools import find_packages, setup

package_name = "cotbot_drivers"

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
    description="ROS 2 hardware & mock drivers for CotBot(TM) v02.00 heads, Dual AM-ARM200, and Diff-Drive Scissor Base.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "head_driver_node = cotbot_drivers.head_driver_node:main",
            "dual_arm_driver_node = cotbot_drivers.dual_arm_driver_node:main",
            "am200_dual_arm_driver_node = cotbot_drivers.am200_dual_arm_driver_node:main",
            "mobile_base_scissor_driver_node = cotbot_drivers.mobile_base_scissor_driver_node:main",
        ],
    },
)
