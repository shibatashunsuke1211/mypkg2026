# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

"""Test knee spring torque calculations."""

import math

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


def test_negative_linear_coefficient():
    """Reject a negative linear spring coefficient."""
    with pytest.raises(ValueError):
        spring_torque(0.5, -2.0, 0.0)


@pytest.mark.parametrize('angle', [
    float('nan'),
    float('inf'),
    float('-inf'),
])
def test_nonfinite_angle(angle):
    """Reject non-finite knee joint angles."""
    with pytest.raises(ValueError):
        spring_torque(angle, 2.0, 0.0)


def test_negative_nonlinear_coefficient():
    """Reject a negative nonlinear spring coefficient."""
    with pytest.raises(ValueError):
        spring_torque(0.5, 2.0, -50.0)


def test_linear_overflow():
    """Detect overflow in the linear spring torque."""
    with pytest.raises(ValueError, match='out of range'):
        spring_torque(1e308, 10.0, 0.0)


def test_nonlinear_overflow():
    """Detect overflow in the nonlinear spring torque."""
    with pytest.raises(ValueError, match='out of range'):
        spring_torque(1e308, 0.0, 50.0)


def test_default_rest_angle():
    """Check the default rest angle of 20 degrees."""
    angle = math.radians(20.0)
    assert spring_torque(angle, 2.0, 50.0) == pytest.approx(0.0)


def test_torque_symmetry():
    """Check torque symmetry around the rest angle."""
    lower = spring_torque(math.radians(10.0), 2.0, 50.0)
    upper = spring_torque(math.radians(30.0), 2.0, 50.0)
    assert lower > 0
    assert lower == pytest.approx(-upper)


def test_cubic_relationship():
    """Check cubic torque scaling with angular displacement."""
    small = spring_torque(0.25, 0.0, 50.0, 0.0)
    large = spring_torque(0.5, 0.0, 50.0, 0.0)
    assert small < 0
    assert large == pytest.approx(8.0 * small)
