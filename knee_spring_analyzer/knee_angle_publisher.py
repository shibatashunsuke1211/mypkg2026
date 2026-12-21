# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Publish simulated knee joint angles."""

import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class KneeAnglePublisher(Node):
    """Publish knee joint angles periodically."""

    def __init__(self):
        """Initialize the publisher and timer."""
        super().__init__('knee_angle_publisher')
        self.pub = self.create_publisher(JointState, 'joint_states', 10)
        self.start_time = self.get_clock().now()
        self.create_timer(0.05, self.cb)

    def cb(self):
        """Publish the current simulated knee angle."""
        now = self.get_clock().now()
        t = (now - self.start_time).nanoseconds / 1e9
        angle = 20.0 + 10.0 * math.sin(math.pi * t)

        msg = JointState()
        msg.header.stamp = now.to_msg()
        msg.name = ['knee_joint']
        msg.position = [math.radians(angle)]
        self.pub.publish(msg)


def main(args=None):
    """Run the knee angle publisher."""
    rclpy.init(args=args)
    node = KneeAnglePublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
