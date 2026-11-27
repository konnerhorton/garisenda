"""A square crossing bounds every crossing angle, for each horizontal movement.

horizontal-movement spec, AC 15 and decision 7: for one transverse source and
a straight, level pipe at plan angle theta to the tunnel, the along, vertical
and lateral derivatives are sin^2 theta, sin^2 theta and sin^2 theta cos theta
of the section's, so the oblique pipe's peak resultant curvature and combined
strains must not exceed the square crossing's. Checked here on the check's
analytical extremes, for each source's horizontal movement: constant volume
(each width method), toward the axis, and Loganathan & Poulos's Eq. 12.
"""

import math

import numpy as np
from hypothesis import given, settings
from hypothesis import strategies as st

import garisenda as gs

u = gs.units

AXIS_DEPTH = 20.0
DIAMETER = 6.0
# The checks whose analytical extremes are compared, by size.
EXTREMES = (
    "axial_tension",
    "axial_compression",
    "bending",
    "tensile_strain",
    "compressive_strain",
)
TOLERANCE = 1e-9  # relative: the extremes are exact peaks, found to 1e-9 m


def tunnel():
    return gs.sources.IdealizedTunnel(
        reference_point=(0, 0),
        azimuth=0 * u.degree,
        diameter=DIAMETER,
        axis_depth=AXIS_DEPTH,
    )


def pipe(angle, depth, diameter, reach):
    """A level pipe through the tunnel's axis in plan at `angle` to it.

    It spans offsets -reach to reach from the axis, whatever the angle, so the
    square and oblique pipes cover the same ground.
    """
    t = tunnel()
    theta = math.radians(angle)
    direction = math.cos(theta) * np.asarray(t.tangent) + math.sin(theta) * np.asarray(
        t.normal
    )
    half = reach / math.sin(theta)
    center = np.array([t.reference_x, t.reference_y])
    ends = [center - half * direction, center + half * direction]
    return gs.utilities.Utility(
        utility_id="P-1",
        vertices=np.array([[*end, depth] for end in ends]),
        diameter=diameter,
    )


def extremes(source, angle, depth, diameter, reach):
    utility = pipe(angle, depth, diameter, reach)
    profile = gs.movement_profile(utility, source, spacing=2 * reach)
    check = gs.check_continuous_pipe(
        profile,
        interval=1.0,
        interaction="greenfield",
        tensile_strain_limit=None,
        compressive_strain_limit=None,
        bending_strain_limit=None,
        radius_of_curvature_limit=None,
    )
    table = check.checks.set_index("check")
    return {name: abs(float(table.loc[name, "analytical"])) for name in EXTREMES}


def assert_bounded(source, angle, depth, diameter, reach):
    oblique = extremes(source, angle, depth, diameter, reach)
    square = extremes(source, 90.0, depth, diameter, reach)
    for name in EXTREMES:
        if math.isnan(square[name]):
            # Nothing of that sign square, so none oblique either.
            assert math.isnan(oblique[name]), name
            continue
        assert oblique[name] <= square[name] * (1 + TOLERANCE), (
            name,
            oblique[name],
            square[name],
        )


angles = st.floats(5.0, 90.0)
diameters = st.floats(0.05, 1.5)
# Above the crown, at 15 m, with a margin to the bore.
depths = st.floats(0.0, AXIS_DEPTH - DIAMETER / 2 - 1.0)
SETTINGS = settings(max_examples=25, deadline=None)


@st.composite
def width_methods(draw):
    choice = draw(st.sampled_from(["mair", "oteo", "oteo_sagaseta"]))
    if choice == "mair":
        return gs.sources.mair_trough_width()
    ratio = draw(st.floats(0.5, 1.0))
    if choice == "oteo":
        return gs.sources.oteo_trough_width(
            trough_width_parameter=draw(st.floats(0.3, 0.6)),
            depth_volume_ratio=ratio,
        )
    return gs.sources.oteo_sagaseta_trough_width(
        ground_parameter=draw(st.floats(0.5, 1.0)), depth_volume_ratio=ratio
    )


@SETTINGS
@given(angles, width_methods(), depths, diameters)
def test_constant_volume(angle, width, depth, diameter):
    source = gs.sources.transverse_trough(
        tunnel(),
        volume_loss=1 * u.percent,
        trough_width=width,
        horizontal_movement=gs.sources.constant_volume(),
    )
    assert_bounded(source, angle, depth, diameter, reach=6 * AXIS_DEPTH)


@SETTINGS
@given(angles, st.floats(0.25, 0.7), diameters)
def test_toward_the_axis(angle, k, diameter):
    source = gs.sources.transverse_surface_trough(
        tunnel(),
        volume_loss=1 * u.percent,
        trough_width_parameter=k,
        horizontal_movement=gs.sources.toward_axis(),
    )
    assert_bounded(source, angle, 0.0, diameter, reach=6 * AXIS_DEPTH)


@SETTINGS
@given(angles, st.sampled_from([0.25, 0.5]), depths, diameters)
def test_loganathan_poulos(angle, poisson_ratio, depth, diameter):
    source = gs.sources.loganathan_poulos(
        tunnel(),
        equivalent_ground_loss=1 * u.percent,
        poisson_ratio=poisson_ratio,
        limit_angle=45 * u.degree,
    )
    assert_bounded(source, angle, depth, diameter, reach=6 * AXIS_DEPTH)
