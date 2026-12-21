# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Test knee spring torque calculations."""

from knee_spring_analyzer.spring_model import spring_torque
import pytest


def test_nonlinear_spring():
    """Check nonlinear spring torque."""
    assert spring_torque(0.5, 2.0, 50.0, 0.0) == pytest.approx(-7.25)


def test_no_spring():
    """Check that torque is zero without a spring."""
    assert spring_torque(0.5, 0.0, 0.0) == 0.0


def test_weak_spring():
    """Check weak linear spring torque."""
    assert spring_torque(0.5, 2.0, 0.0, 0.0) == pytest.approx(-1.0)


def test_strong_spring():
    """Check strong linear spring torque."""
    assert spring_torque(0.5, 10.0, 0.0, 0.0) == pytest.approx(-5.0)


def test_rest_angle():
    """Check that torque is zero at the rest angle."""
    assert spring_torque(0.5, 2.0, 50.0, 0.5) == pytest.approx(0.0)


def test_reverse_direction():
    """Check the restoring torque for negative displacement."""
    assert spring_torque(-0.5, 2.0, 50.0, 0.0) == pytest.approx(7.25)
