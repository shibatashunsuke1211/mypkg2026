# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Test ROS 2 communication for knee spring analysis."""

import math
import time

import pytest
import rclpy
from sensor_msgs.msg import JointState


def test_spring_communication():
    """Verify communication between the two ROS 2 nodes."""
    rclpy.init()
    node = rclpy.create_node('spring_communication_test')

    angles = {}
    torques = {}

    def receive_angle(msg):
        stamp = msg.header.stamp
        key = (stamp.sec, stamp.nanosec)
        angles[key] = msg

    def receive_torque(msg):
        stamp = msg.header.stamp
        key = (stamp.sec, stamp.nanosec)
        torques[key] = msg

    try:
        node.create_subscription(
            JointState, 'joint_states', receive_angle, 10)
        node.create_subscription(
            JointState, 'spring_torques', receive_torque, 10)

        deadline = time.monotonic() + 10.0

        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            if len(angles.keys() & torques.keys()) >= 20:
                break

        common = angles.keys() & torques.keys()
        assert len(common) >= 20, 'Insufficient matching messages'

        for key in common:
            source = angles[key]
            result = torques[key]

            assert source.name == ['knee_joint']
            assert len(source.position) == 1
            assert len(result.position) == 4
            assert len(result.effort) == 4

            angle = source.position[0]
            assert math.radians(10.0) <= angle <= math.radians(30.0)

            assert result.name == [
                'no_spring',
                'linear_weak',
                'linear_strong',
                'nonlinear',
            ]

            error = angle - math.radians(20.0)

            expected = [
                0.0,
                -2.0 * error,
                -10.0 * error,
                -2.0 * error - 50.0 * error**3,
            ]

            assert list(result.position) == pytest.approx([angle] * 4)
            assert list(result.effort) == pytest.approx(expected)

    finally:
        node.destroy_node()
        rclpy.try_shutdown()
