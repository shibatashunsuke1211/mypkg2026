# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Launch the knee angle publisher and spring torque calculator."""

import launch
import launch_ros.actions


def generate_launch_description():
    """Launch both nodes for knee spring analysis."""
    publisher = launch_ros.actions.Node(
        package='knee_spring_analyzer',
        executable='knee_angle_publisher',
        output='screen'
    )

    calculator = launch_ros.actions.Node(
        package='knee_spring_analyzer',
        executable='spring_torque_calculator',
        output='screen'
    )

    return launch.LaunchDescription([publisher, calculator])
