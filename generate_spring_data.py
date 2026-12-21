# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Generate knee spring torque data for gnuplot."""

import math

from knee_spring_analyzer.spring_model import spring_torque


def main():
    """Calculate spring torques from 0 to 90 degrees."""
    cases = [
        (0.0, 0.0),
        (2.0, 0.0),
        (10.0, 0.0),
        (2.0, 50.0),
    ]

    for degree in range(91):
        angle = math.radians(degree)
        torques = [
            spring_torque(angle, k1, k3)
            for k1, k3 in cases
        ]
        print(degree, *torques)


if __name__ == '__main__':
    main()
