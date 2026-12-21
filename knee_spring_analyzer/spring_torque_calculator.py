# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Compare knee joint torques for different spring models."""

from knee_spring_analyzer.spring_model import spring_torque
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class SpringTorqueCalculator(Node):
    """Calculate and publish knee spring torques."""

    def __init__(self):
        """Initialize the subscriber and publisher."""
        super().__init__('spring_torque_calculator')

        self.sub = self.create_subscription(
            JointState, 'joint_states', self.cb, 10)
        self.pub = self.create_publisher(
            JointState, 'spring_torques', 10)

        self.spring_cases = [
            ('no_spring', 0.0, 0.0),
            ('linear_weak', 2.0, 0.0),
            ('linear_strong', 10.0, 0.0),
            ('nonlinear', 2.0, 50.0),
        ]

    def cb(self, msg):
        """Calculate spring torques from received joint states."""
        if len(msg.name) != len(msg.position):
            self.get_logger().warning('Invalid joint state dimensions.')
            return

        if msg.name.count('knee_joint') != 1:
            self.get_logger().warning('Expected exactly one knee_joint.')
            return

        index = msg.name.index('knee_joint')
        angle = msg.position[index]

        result = JointState()
        result.header = msg.header

        try:
            for name, k1, k3 in self.spring_cases:
                torque = spring_torque(angle, k1, k3)
                result.name.append(name)
                result.position.append(angle)
                result.effort.append(torque)
        except ValueError as error:
            self.get_logger().warning(str(error))
            return

        self.pub.publish(result)


def main(args=None):
    """Run the spring torque calculator."""
    rclpy.init(args=args)
    node = SpringTorqueCalculator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
