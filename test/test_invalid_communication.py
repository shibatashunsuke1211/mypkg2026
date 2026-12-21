# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Test invalid joint states and communication recovery."""

import math
import time

import pytest
import rclpy
from sensor_msgs.msg import JointState


INVALID_CASES = [
    ('missing_knee', ['hip_joint'], [0.1]),
    ('duplicate_knee', ['knee_joint', 'knee_joint'], [0.3, 0.5]),
    ('size_mismatch', ['hip_joint', 'knee_joint'], [0.3]),
    ('nan', ['knee_joint'], [math.nan]),
    ('positive_infinity', ['knee_joint'], [math.inf]),
    ('negative_infinity', ['knee_joint'], [-math.inf]),
    ('overflow', ['knee_joint'], [1e308]),
]


def test_invalid_communication():
    """Verify rejection of invalid inputs and recovery."""
    rclpy.init()
    node = rclpy.create_node('invalid_communication_test')

    received = {}

    def receive_torque(msg):
        stamp = msg.header.stamp
        key = (stamp.sec, stamp.nanosec)
        received[key] = msg

    publisher = node.create_publisher(
        JointState, 'joint_states', 10)

    node.create_subscription(
        JointState, 'spring_torques', receive_torque, 10)

    def send_state(names, positions, number):
        msg = JointState()
        msg.header.stamp.sec = number
        msg.name = names
        msg.position = positions
        publisher.publish(msg)

    def wait_for_result(number, timeout=5.0):
        deadline = time.monotonic() + timeout
        key = (number, 0)

        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.05)
            if key in received:
                return received[key]

        pytest.fail(f'No response for message {number}')

    try:
        deadline = time.monotonic() + 10.0

        while time.monotonic() < deadline:
            if (publisher.get_subscription_count() >= 1 and
                    node.count_publishers('spring_torques') >= 1):
                break
            rclpy.spin_once(node, timeout_sec=0.1)
        else:
            pytest.fail('Communication setup timed out')

        send_state(['knee_joint'], [math.radians(30.0)], 1)
        initial = wait_for_result(1)

        assert list(initial.effort) == pytest.approx([
            0.0, -0.3490658504, -1.7453292520, -0.6148946971
        ])

        for number, (case, names, positions) in enumerate(
                INVALID_CASES, start=2):
            send_state(names, positions, number)

            deadline = time.monotonic() + 0.5

            while time.monotonic() < deadline:
                rclpy.spin_once(node, timeout_sec=0.05)

            assert (number, 0) not in received, case

        send_state(['knee_joint'], [math.radians(10.0)], 100)
        recovered = wait_for_result(100)

        assert list(recovered.effort) == pytest.approx([
            0.0, 0.3490658504, 1.7453292520, 0.6148946971
        ])

        assert set(received) == {(1, 0), (100, 0)}

    finally:
        node.destroy_node()
        rclpy.try_shutdown()
