# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Test knee spring torque calculations."""

from knee_spring_analyzer.spring_model import spring_torque
import pytest


def test_nonlinear_spring():
    """Check nonlinear spring torque."""
    assert spring_torque(0.5, 2.0, 50.0, 0.0) == pytest.approx(-7.25)
