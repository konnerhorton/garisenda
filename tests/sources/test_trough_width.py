"""The trough width methods against the spec's hand calculation (M2 (b))."""

import numpy as np
import pytest

import garisenda as gs

u = gs.units
Z0 = 20.0  # M1's tunnel: axis depth 20 m, D = 6 m, crown at 17 m
D = 6.0

# Case A: depth -> (K, i) for Mair's method, by hand (spec, "Hand calculation").
MAIR = {0.0: (0.5, 10.0), 10.0: (0.675, 6.75), 15.0: (1.025, 5.125)}
MAIR_CROWN = (1.4916667, 4.475)


def taylor_k(z):
    """Taylor (1995), Eq. 5."""
    return 0.325 + 0.175 / (1 - z / Z0)


def mair_k(z):
    """Mair & Taylor (1997), Eq. 8."""
    return (0.175 + 0.325 * (1 - z / Z0)) / (1 - z / Z0)


@pytest.mark.parametrize(("depth", "expected"), MAIR.items())
def test_mair_width_against_case_a(depth, expected):
    k, i = expected
    width = gs.sources.mair_trough_width().at(depth=depth, axis_depth=Z0, diameter=D)
    assert width == pytest.approx(i, rel=1e-12)
    assert taylor_k(depth) == pytest.approx(k, rel=1e-12)
    assert mair_k(depth) == pytest.approx(k, rel=1e-12)


@pytest.mark.parametrize("depth", [0.0, 10.0, 15.0, 17.0])
def test_mair_width_is_k_times_depth_to_axis(depth):
    width = gs.sources.mair_trough_width().at(depth=depth, axis_depth=Z0, diameter=D)
    for k in (taylor_k(depth), mair_k(depth)):
        assert width == pytest.approx(k * (Z0 - depth), rel=1e-12)


def test_mair_width_at_the_crown():
    k, i = MAIR_CROWN
    width = gs.sources.mair_trough_width().at(depth=17.0, axis_depth=Z0, diameter=D)
    assert width == pytest.approx(i, rel=1e-12)
    assert mair_k(17.0) == pytest.approx(k, rel=1e-6)


def test_mair_width_is_finite_at_the_axis():
    width = gs.sources.mair_trough_width().at(depth=Z0, axis_depth=Z0, diameter=D)
    assert width == pytest.approx(0.175 * Z0, rel=1e-12)


@pytest.mark.parametrize(("depth", "mair"), [(2, 9.35), (12, 6.1), (17, 4.475)])
def test_widths_of_case_e(depth, mair):
    assert gs.sources.mair_trough_width().at(
        depth=depth, axis_depth=Z0, diameter=D
    ) == (pytest.approx(mair, rel=1e-12))


def test_width_takes_arrays():
    width = gs.sources.mair_trough_width().at(
        depth=np.array([0.0, 10.0]), axis_depth=Z0, diameter=D
    )
    np.testing.assert_allclose(width, [10.0, 6.75], rtol=1e-12)


def test_methods_and_records():
    mair = gs.sources.mair_trough_width()
    assert mair.name == "Mair et al. (1993), clay"
    assert mair.coefficients(axis_depth=Z0, diameter=D) == (0.175, 0.325)
    assert mair.inputs == ()
    assert "Mair & Taylor (1997)" in mair.source
    assert "clays" in mair.assumptions[0]
    assert mair.depth_volume_ratio == 1.0
    assert mair.range_flags == ()
    assert not mair.crown_limit_by_garisenda
