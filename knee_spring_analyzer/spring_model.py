# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Calculate knee joint spring torque."""

import math


def spring_torque(q2, k1, k3, q0=math.radians(20.0)):
    """Calculate spring torque in Nm using angles in radians."""
    if not all(math.isfinite(v) for v in (q2, k1, k3, q0)):
        raise ValueError("All inputs must be finite.")

    if k1 < 0 or k3 < 0:
        raise ValueError("Spring coefficients must be non-negative.")

    error = q2 - q0

    try:
        torque = -k1 * error
        if k3 != 0:
            torque -= k3 * error**3
    except OverflowError:
        raise ValueError("Spring torque is out of range.") from None

    if not math.isfinite(torque):
        raise ValueError("Spring torque is out of range.")

    return torque
