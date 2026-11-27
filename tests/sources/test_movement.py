"""The source interface's horizontal movement fields and `resolved`."""

import numpy as np
import pytest

import garisenda as gs
from garisenda.sources._movement import resolved

u = gs.units

NORTH = gs.sources.IdealizedTunnel(
    reference_point=(0, 0), azimuth=20 * u.degree, diameter=6.0, axis_depth=20.0
)
CROSSING = gs.sources.IdealizedTunnel(
    reference_point=(5, -3), azimuth=75 * u.degree, diameter=5.0, axis_depth=30.0
)


def sources():
    return {
        "surface": gs.sources.transverse_surface_trough(
            NORTH,
            volume_loss=1 * u.percent,
            trough_width_parameter=0.5,
            horizontal_movement=gs.sources.toward_axis(),
        ),
        "depth": gs.sources.transverse_trough(
            NORTH,
            volume_loss=1 * u.percent,
            trough_width=gs.sources.mair_trough_width(),
            horizontal_movement=gs.sources.constant_volume(),
        ),
        "loganathan_poulos": gs.sources.loganathan_poulos(
            NORTH,
            equivalent_ground_loss=1 * u.percent,
            poisson_ratio=0.3,
            limit_angle=45 * u.degree,
        ),
    }


def points(count=40, seed=1):
    rng = np.random.default_rng(seed)
    return (
        rng.uniform(-30, 30, count),
        rng.uniform(-30, 30, count),
        rng.uniform(0, 10, count),
    )


def unit(vector):
    return vector / np.linalg.norm(vector)


@pytest.mark.parametrize("name", ["surface", "depth", "loganathan_poulos"])
def test_resolved_is_the_projection(name):
    x, y, depth = points()
    movement = sources()[name].evaluate(x=x, y=y, depth=depth)
    rng = np.random.default_rng(7)
    for _ in range(5):
        e = np.stack([unit(rng.normal(size=3)) for _ in range(3)])
        a = unit(rng.normal(size=3))
        got = resolved(movement, e, a)
        expected = [
            movement.displacement @ e.T,
            np.einsum("ki,nij,j->nk", e, movement.gradient, a),
            np.einsum("ki,nijm,j,m->nk", e, movement.hessian, a, a),
            np.einsum("ki,nijml,j,m,l->nk", e, movement.third_derivative, a, a, a),
        ]
        assert got.shape == (x.size, 4, 3)
        for order, values in enumerate(expected):
            np.testing.assert_allclose(got[:, order, :], values, rtol=1e-12, atol=1e-18)


def test_resolved_takes_one_direction_and_a_lower_order():
    x, y, depth = points()
    movement = sources()["depth"].evaluate(x=x, y=y, depth=depth)
    e = np.array([0.0, 0.0, 1.0])
    got = resolved(movement, e, order=0)
    assert got.shape == (x.size, 1, 1)
    np.testing.assert_array_equal(got[:, 0, 0], movement.displacement[:, 2])
    with pytest.raises(ValueError, match="needs the line's direction"):
        resolved(movement, e, order=1)


@pytest.mark.parametrize("name", ["surface", "depth", "loganathan_poulos"])
def test_each_source_gives_horizontal_movement_along_its_normal(name):
    x, y, depth = points()
    movement = sources()[name].evaluate(x=x, y=y, depth=depth)
    assert movement.horizontal_given.dtype == bool
    assert movement.horizontal_given.all()
    np.testing.assert_array_equal(
        movement.horizontal_directions, [[*NORTH.normal, 0.0]]
    )


def test_superposition_gives_both_normals():
    twins = gs.superpose(
        north=sources()["surface"],
        crossing=gs.sources.transverse_surface_trough(
            CROSSING,
            volume_loss=1 * u.percent,
            trough_width_parameter=0.5,
            horizontal_movement=gs.sources.toward_axis(),
        ),
    )
    x, y, depth = points()
    movement = twins.evaluate(x=x, y=y, depth=depth)
    assert movement.horizontal_given.all()
    assert {tuple(row) for row in movement.horizontal_directions} == {
        (*NORTH.normal, 0.0),
        (*CROSSING.normal, 0.0),
    }


def test_superposition_of_parallel_tunnels_lists_the_normal_once():
    south = NORTH.parallel(offset=15, diameter=6, axis_depth=20)
    twins = gs.superpose(
        north=sources()["surface"],
        south=gs.sources.transverse_surface_trough(
            south,
            volume_loss=1 * u.percent,
            trough_width_parameter=0.5,
            horizontal_movement=gs.sources.toward_axis(),
        ),
    )
    movement = twins.evaluate(x=[0.0], y=[0.0], depth=[0.0])
    assert movement.horizontal_directions.shape == (1, 3)


def test_the_fields_are_shape_checked():
    movement = sources()["surface"].evaluate(x=[0.0, 5.0], y=[0.0, 0.0], depth=[0, 0])
    arrays = (
        movement.displacement,
        movement.gradient,
        movement.hessian,
        movement.third_derivative,
        movement.verdict,
        movement.flags,
    )
    with pytest.raises(ValueError, match=r"horizontal_given has shape \(3,\)"):
        gs.sources.Movement(
            *arrays, np.ones(3, dtype=bool), movement.horizontal_directions
        )
    for directions in (np.empty((0, 3)), np.ones((1, 2)), np.ones(3)):
        with pytest.raises(ValueError, match="horizontal_directions has shape"):
            gs.sources.Movement(*arrays, movement.horizontal_given, directions)
