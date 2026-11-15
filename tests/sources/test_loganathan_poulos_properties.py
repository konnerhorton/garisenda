"""Loganathan & Poulos (1998)'s derivatives: by hand, by central differences.

Criterion 4 of `docs/work/loganathan-poulos.md`.
"""

import itertools
import math

import numpy as np
import pytest

import garisenda as gs

u = gs.units
H, D = 20.0, 6.0
R = D / 2


def source(*, nu=0.5, beta=45.0, azimuth=0.0):
    return gs.sources.loganathan_poulos(
        gs.sources.IdealizedTunnel(
            reference_point=(3.0, -7.0),
            azimuth=azimuth * u.degree,
            diameter=D,
            axis_depth=H,
        ),
        equivalent_ground_loss=1 * u.percent,
        poisson_ratio=nu,
        limit_angle=beta * u.degree,
    )


def point(field, offset, depth, station=4.0):
    t = field.tunnel
    x = t.reference_x + station * t.tangent[0] + offset * t.normal[0]
    y = t.reference_y + station * t.tangent[1] + offset * t.normal[1]
    return np.array([x, y, depth])


def test_hand_derivatives_over_the_axis_at_the_surface():
    field = source()
    movement = evaluate(field, point(field, 0.0, 0.0))
    n = np.array([*field.tunnel.normal, 0.0])
    a = field.surface_decay
    # d2S/do2 = -2 * 4 (1 - nu) R^2 eps0 (1/H^2 + a) / H
    curvature = float(n @ movement.hessian[0, 2] @ n)
    assert curvature == pytest.approx(
        -2 * 4 * 0.5 * R**2 * 0.01 * (1 / H**2 + a) / H, rel=1e-12
    )
    assert curvature == pytest.approx(-9.1956522e-5, rel=0, abs=5e-13)
    # du_n/do = -R^2 eps0 (1 + kappa) / H^2
    slope = float(n @ movement.gradient[0] @ n)
    assert slope == pytest.approx(-(R**2) * 0.01 * 2 / H**2, rel=1e-12)
    assert slope == pytest.approx(-4.5e-4, rel=1e-12)


POINTS = [
    (offset, depth)
    for depth in (0.0, 5.0, 16.0, 20.0, 26.0)
    for offset in (0.0, 4.0, -4.0, 9.0, -9.0)
    if math.hypot(offset, depth - H) > R
]
FIELDS = [
    {"nu": 0.5, "beta": 45.0, "azimuth": 0.0},
    {"nu": 0.3, "beta": 30.0, "azimuth": 30.0},
]


def evaluate(field, where):
    return field.evaluate(x=where[0], y=where[1], depth=where[2])


@pytest.mark.parametrize("inputs", FIELDS)
@pytest.mark.parametrize(("offset", "depth"), POINTS)
def test_derivatives_match_finite_differences(inputs, offset, depth):
    field = source(**inputs)
    base = point(field, offset, depth)
    # The field changes over the least of i and the distance from the axis.
    length = min(field.width, math.hypot(offset, depth - H))
    # Small enough near the surface not to step above it by more than the
    # depth tolerance.
    step = min(1e-4 * length, 5e-4)
    size = R**2 * 0.01 / length
    movement = evaluate(field, base)
    for j in range(3):
        shift = np.zeros(3)
        shift[j] = step
        ahead = evaluate(field, base + shift)
        behind = evaluate(field, base - shift)
        np.testing.assert_allclose(
            (ahead.displacement[0] - behind.displacement[0]) / (2 * step),
            movement.gradient[0, :, j],
            rtol=0,
            atol=1e-6 * size / length,
        )
        np.testing.assert_allclose(
            (ahead.gradient[0] - behind.gradient[0]) / (2 * step),
            movement.hessian[0, :, :, j],
            rtol=0,
            atol=1e-6 * size / length**2,
        )
        np.testing.assert_allclose(
            (ahead.hessian[0] - behind.hessian[0]) / (2 * step),
            movement.third_derivative[0, :, :, :, j],
            rtol=0,
            atol=1e-6 * size / length**3,
        )


@pytest.mark.parametrize("inputs", FIELDS)
@pytest.mark.parametrize(("offset", "depth"), POINTS)
def test_derivatives_are_symmetric(inputs, offset, depth):
    field = source(**inputs)
    movement = evaluate(field, point(field, offset, depth))
    np.testing.assert_array_equal(movement.hessian, np.swapaxes(movement.hessian, 2, 3))
    third = movement.third_derivative[0]
    for axes in itertools.combinations((1, 2, 3), 2):
        np.testing.assert_array_equal(third, np.swapaxes(third, *axes))


@pytest.mark.parametrize("inputs", FIELDS)
def test_nothing_changes_along_the_tunnel(inputs):
    field = source(**inputs)
    tangent = np.array([*field.tunnel.tangent, 0.0])
    movement = evaluate(field, point(field, 5.0, 10.0))
    np.testing.assert_allclose(movement.gradient[0] @ tangent, 0.0, atol=1e-18)
    np.testing.assert_allclose(movement.hessian[0] @ tangent, 0.0, atol=1e-18)
    np.testing.assert_allclose(movement.third_derivative[0] @ tangent, 0.0, atol=1e-18)
