"""Oteo et al. (2003)'s trough width at depth against the spec's hand values.

The acceptance criteria of `docs/work/oteo-trough-width.md`: hand calculations
from Fig. 13 as printed, on a tunnel with z0 = 20 m, D = 6 m, V_L = 1 %.
"""

import dataclasses
import math
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest
from doubles import (
    building_check,
    continuous_check,
    jointed_check,
    without_unchecked_range,
)

import garisenda as gs

u = gs.units
Z0, D = 20.0, 6.0
INVERT = Z0 + D / 2
VOLUME = 0.28274334  # V_L A, m^2/m, printed to 8 figures
AZIMUTHS = [0.0, 30.0]


def golden(text):
    """A hand value printed to 8 figures, and its tolerance.

    The equations are closed form, so each value is checked to 1e-9 relative
    plus half a unit in its last printed digit.
    """
    value = Decimal(text)
    half_unit = float(Decimal(5).scaleb(value.as_tuple().exponent - 1))
    return pytest.approx(float(value), rel=0, abs=half_unit + 1e-9 * abs(float(value)))


def tunnel(azimuth=0.0):
    return gs.sources.IdealizedTunnel(
        reference_point=(0, 0),
        azimuth=azimuth * u.degree,
        diameter=D,
        axis_depth=Z0,
    )


def oteo(k=0.5, theta=0.9):
    return gs.sources.oteo_trough_width(
        trough_width_parameter=k, depth_volume_ratio=theta
    )


def oteo_sagaseta(eta=1.0, theta=0.9):
    return gs.sources.oteo_sagaseta_trough_width(
        ground_parameter=eta, depth_volume_ratio=theta
    )


def trough(width=None, azimuth=0.0):
    return gs.sources.transverse_trough(
        tunnel(azimuth),
        volume_loss=1 * u.percent,
        trough_width=width if width is not None else oteo(),
        horizontal_movement=gs.sources.constant_volume(),
    )


def at(source, offset, depth, station=0.0):
    """Evaluate at a station and offset from the tunnel's reference point."""
    t = source.tunnel
    offset = np.atleast_1d(np.asarray(offset, dtype=float))
    x = t.reference_x + station * t.tangent[0] + offset * t.normal[0]
    y = t.reference_y + station * t.tangent[1] + offset * t.normal[1]
    return source.evaluate(x=x, y=y, depth=np.broadcast_to(depth, offset.shape))


def normal_part(source, movement):
    return movement.displacement @ np.array([*source.tunnel.normal, 0.0])


# Criterion 1: settlement at depth, k = 0.5. (o, z, i, S)
CASE_K = [
    (0.0, 10.0, "5.6521739", "0.017960956"),
    (5.0, 10.0, "5.6521739", "0.012145128"),
    (0.0, 17.0, "2.6086957", "0.038915404"),
    (5.0, 17.0, "2.6086957", "0.0062002189"),
    (10.0, 16.0, "3.0434783", "0.00015096312"),
]
# Criterion 2: the eta variant, eta = 1.0. (o, z, i, S)
CASE_ETA = [
    (0.0, 10.0, "5.1660870", "0.019650936"),
    (5.0, 10.0, "5.1660870", "0.012301948"),
    (0.0, 17.0, "2.3843478", "0.042577028"),
    (5.0, 17.0, "2.3843478", "0.0047236910"),
]


@pytest.mark.parametrize("azimuth", AZIMUTHS)
@pytest.mark.parametrize(
    ("make", "case"),
    [(oteo, row) for row in CASE_K] + [(oteo_sagaseta, row) for row in CASE_ETA],
)
def test_settlement_at_depth(azimuth, make, case):
    offset, depth, width, settlement = case
    source = trough(make(), azimuth)
    assert source.width_at(depth) == golden(width)
    movement = at(source, offset, depth, station=12.5)
    assert movement.displacement[0, 2] == golden(settlement)
    assert movement.verdict[0] == "within"


# Criterion 3: the step at the surface


def surface_trough(azimuth=0.0):
    return gs.sources.transverse_surface_trough(
        tunnel(azimuth),
        volume_loss=1 * u.percent,
        trough_width_parameter=0.5,
        horizontal_movement=gs.sources.toward_axis(),
    )


OFFSETS = [-25.0, -10.0, -3.3, 0.0, 4.1, 5.0, 10.0, 17.32, 30.0]


@pytest.mark.parametrize("azimuth", AZIMUTHS)
def test_at_the_surface_settlement_is_the_surface_troughs(azimuth):
    mine = at(trough(azimuth=azimuth), OFFSETS, 0.0)
    theirs = at(surface_trough(azimuth), OFFSETS, 0.0)
    np.testing.assert_allclose(
        mine.displacement[:, 2], theirs.displacement[:, 2], rtol=1e-12, atol=0
    )
    np.testing.assert_allclose(
        mine.gradient[:, 2, :2], theirs.gradient[:, 2, :2], rtol=1e-12, atol=1e-18
    )
    np.testing.assert_allclose(
        mine.hessian[:, 2, :2, :2],
        theirs.hessian[:, 2, :2, :2],
        rtol=1e-12,
        atol=1e-18,
    )
    np.testing.assert_allclose(
        mine.third_derivative[:, 2, :2, :2, :2],
        theirs.third_derivative[:, 2, :2, :2, :2],
        rtol=1e-12,
        atol=1e-18,
    )


def test_at_the_surface_against_the_hand_values():
    source = trough()
    movement = at(source, [0.0, 5.0], 0.0)
    assert movement.displacement[0, 2] == golden("0.011279827")
    assert movement.displacement[1, 2] == golden("0.0099544126")
    horizontal = normal_part(source, movement)
    assert horizontal[1] == golden("-0.0021640027")
    assert normal_part(source, at(surface_trough(), 5.0, 0.0))[0] == golden(
        "-0.0024886032"
    )


def test_just_below_the_surface_theta_applies():
    source = trough()
    assert source.width_at(0.002) == golden("9.9991304")
    movement = at(source, [0.0, 5.0], 0.002)
    assert movement.displacement[0, 2] == golden("0.010152727")
    assert movement.displacement[1, 2] == golden("0.0089595556")
    assert normal_part(source, movement)[1] == golden("-0.0019478989")


def test_within_the_depth_tolerance_theta_is_one():
    source = trough()
    depth = 0.0005
    i = source.width_at(depth)
    settlement = at(source, 0.0, depth).displacement[0, 2]
    # theta = 1: the volume sqrt(2 pi) i S_max is V_L A.
    area = math.pi * D**2 / 4
    assert math.sqrt(2 * math.pi) * i * settlement == pytest.approx(
        0.01 * area, rel=1e-12
    )


# Criterion 4: volume


@pytest.mark.parametrize(
    ("depth", "volume"),
    [
        (0.0, "0.28274334"),
        (5.0, "0.25446900"),
        (10.0, "0.25446900"),
        (17.0, "0.25446900"),
    ],
)
def test_volume(depth, volume):
    source = trough()
    i = source.width_at(depth)
    offsets = np.linspace(-10 * i, 10 * i, 20001)
    settlement = at(source, offsets, depth).displacement[:, 2]
    # The trapezoid rule by hand: numpy.trapz is gone from numpy 2.4 and
    # numpy.trapezoid is newer than numpy's floor.
    area = float(np.sum((settlement[1:] + settlement[:-1]) * np.diff(offsets)) / 2)
    assert area == golden(volume)


# Criterion 5: the width reaches zero at the invert


@pytest.mark.parametrize(("make", "i0"), [(oteo, 10.0), (oteo_sagaseta, 9.14)])
def test_width_from_the_surface_to_the_invert(make, i0):
    width = make()
    assert width.at(depth=0.0, axis_depth=Z0, diameter=D) == pytest.approx(
        i0, rel=1e-12
    )
    assert width.at(depth=INVERT, axis_depth=Z0, diameter=D) == pytest.approx(
        0.0, abs=1e-12
    )
    c0, c1 = width.coefficients(axis_depth=Z0, diameter=D)
    assert c0 == pytest.approx(i0 * D / (2 * Z0 * INVERT), rel=1e-12)
    assert c1 == pytest.approx(i0 / INVERT, rel=1e-12)


def test_coefficients_for_k():
    c0, c1 = oteo().coefficients(axis_depth=Z0, diameter=D)
    assert c0 == golden("0.065217391")
    assert c1 == golden("0.43478261")


# Criterion 6: horizontal movement


@pytest.mark.parametrize(
    ("make", "offset", "depth", "horizontal"),
    [
        (oteo, 5.0, 10.0, "-0.0046712030"),
        (oteo, 5.0, 17.0, "-0.0051668491"),
        (oteo, 10.0, 16.0, "-0.00021566160"),
        (oteo_sagaseta, 5.0, 10.0, "-0.0047315186"),
    ],
)
@pytest.mark.parametrize("azimuth", AZIMUTHS)
def test_horizontal_movement(azimuth, make, offset, depth, horizontal):
    source = trough(make(), azimuth)
    movement = at(source, [offset, -offset, 0.0], depth, station=-4.0)
    normal = normal_part(source, movement)
    assert normal[0] == golden(horizontal)
    assert -normal[1] == golden(horizontal)
    assert normal[2] == 0.0
    # Toward the invert: u_n = -o S / (z_i - z).
    assert normal[0] == pytest.approx(
        -offset * movement.displacement[0, 2] / (INVERT - depth), rel=1e-12
    )


INTERIOR = [(o, z) for z in (5.0, 12.0) for o in (-8.0, -3.0, 3.0, 8.0)]


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
@pytest.mark.parametrize(("offset", "depth"), INTERIOR)
def test_constant_volume(make, offset, depth):
    source = trough(make(), azimuth=30.0)
    movement = at(source, offset, depth, station=3.0)
    scale = movement.displacement[0, 2] / source.width_at(depth)
    assert abs(float(np.trace(movement.gradient[0]))) <= 1e-12 * scale


# Criterion 7: derivatives


def step_derivatives(source, base, step):
    """Central differences of displacement, gradient and Hessian at a point."""
    out = []
    for j in range(3):
        shift = np.zeros(3)
        shift[j] = step
        ahead = source.evaluate(
            x=base[0] + shift[0], y=base[1] + shift[1], depth=base[2] + shift[2]
        )
        behind = source.evaluate(
            x=base[0] - shift[0], y=base[1] - shift[1], depth=base[2] - shift[2]
        )
        out.append(
            tuple(
                (getattr(ahead, name)[0] - getattr(behind, name)[0]) / (2 * step)
                for name in ("displacement", "gradient", "hessian")
            )
        )
    return out


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
@pytest.mark.parametrize(("offset", "depth"), INTERIOR)
def test_derivatives_against_central_differences(make, offset, depth):
    source = trough(make(), azimuth=30.0)
    t = source.tunnel
    base = np.array(
        [
            t.reference_x + 7.0 * t.tangent[0] + offset * t.normal[0],
            t.reference_y + 7.0 * t.tangent[1] + offset * t.normal[1],
            depth,
        ]
    )
    i = source.width_at(depth)
    q = source.volume_factor
    movement = source.evaluate(x=base[0], y=base[1], depth=base[2])
    for j, (gradient, hessian, third) in enumerate(
        step_derivatives(source, base, 1e-4 * i)
    ):
        np.testing.assert_allclose(
            gradient, movement.gradient[0, :, j], rtol=0, atol=1e-6 * q / i**2
        )
        np.testing.assert_allclose(
            hessian, movement.hessian[0, :, :, j], rtol=0, atol=1e-6 * q / i**3
        )
        np.testing.assert_allclose(
            third,
            movement.third_derivative[0, :, :, :, j],
            rtol=0,
            atol=1e-6 * q / i**4,
        )


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
def test_derivatives_are_theta_times_the_constant_volume_field(make):
    width = make()
    unscaled = dataclasses.replace(width, depth_volume_ratio=1.0)
    offsets = [o for o, _ in INTERIOR]
    depths = [z for _, z in INTERIOR]
    mine = at(trough(width, 30.0), offsets, depths)
    theirs = at(trough(unscaled, 30.0), offsets, depths)
    for name in ("displacement", "gradient", "hessian", "third_derivative"):
        np.testing.assert_allclose(
            getattr(mine, name), 0.9 * getattr(theirs, name), rtol=1e-12, atol=1e-20
        )


# Criterion 8: segments at any angle and changing depth

# The zeros of r^4 - 6 r^2 + 3, the oblique roots, exactly.
OBLIQUE_ROOTS = (math.sqrt(3 - math.sqrt(6)), math.sqrt(3 + math.sqrt(6)))


def test_a_level_segment_at_45_degrees():
    source = trough()
    t, n = np.array(source.tunnel.tangent), np.array(source.tunnel.normal)
    # Offsets from -20 m to 20 m, at 45 degrees to the tunnel, 10 m deep.
    direction = (n + t) / math.sqrt(2)
    start = np.array([*(-20.0 * (n + t)), 10.0])
    end = np.array([*(20.0 * (n + t)), 10.0])
    length = 40.0 * math.sqrt(2)
    # 10 m along the segment from where it crosses the axis: |o| = 5 sqrt(2).
    point = 10.0 * direction
    movement = source.evaluate(x=point[0], y=point[1], depth=10.0)
    assert movement.displacement[0, 2] == golden("0.0082124878")
    i = 5.6521739130434785
    assert source.width_at(10.0) == pytest.approx(i, rel=1e-12)
    roots = (0.0, 1.0, math.sqrt(3), *OBLIQUE_ROOTS)
    offsets = sorted({sign * root * i for root in roots for sign in (-1, 1)})
    expected = (np.array(offsets) + 20.0) * math.sqrt(2)
    found = source.critical_distances(start=start, end=end)
    found = found[(found > 1e-6) & (found < length - 1e-6)]
    np.testing.assert_allclose(found, expected, rtol=0, atol=1e-8)


def eight_functions(source, distance, start, end):
    """The functions whose zeros are critical distances, and their scales."""
    start, end = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    length = float(np.linalg.norm(end - start))
    a = (end - start) / length
    lateral = np.array([a[1], -a[0], 0.0]) / math.hypot(a[0], a[1])
    vertical = np.cross(lateral, a)
    e = np.stack([a, vertical, lateral])
    points = start + distance[:, None] * a
    m = source.evaluate(x=points[:, 0], y=points[:, 1], depth=points[:, 2])
    orders = [
        np.einsum("ei,nij,j->ne", e, m.gradient, a),
        np.einsum("ei,nijk,j,k->ne", e, m.hessian, a, a),
        np.einsum("ei,nijkl,j,k,l->ne", e, m.third_derivative, a, a, a),
    ]
    feature = source.feature_length(start=start, end=end)
    displacement = np.max(np.linalg.norm(m.displacement, axis=1))
    scales = [
        max(np.max(np.abs(order)), displacement / feature**n)
        for n, order in enumerate(orders, start=1)
    ]
    values = np.concatenate([orders[0], orders[1], orders[2][:, 1:]], axis=1)
    return values, np.array(scales)[np.array([0, 0, 0, 1, 1, 1, 2, 2])]


def test_a_segment_that_changes_depth():
    source = trough()
    start, end = (-10.0, -10.0, 4.0), (10.0, 10.0, 16.0)
    movement = source.evaluate(x=[0.0, 10.0], y=[0.0, 10.0], depth=[10.0, 16.0])
    normal = normal_part(source, movement)
    assert movement.displacement[0, 2] == golden("0.017960956")
    assert normal[0] == 0.0
    assert movement.displacement[1, 2] == golden("0.00015096312")
    assert normal[1] == golden("-0.00021566160")
    distances = source.critical_distances(start=start, end=end)
    assert distances.size
    length = float(np.linalg.norm(np.subtract(end, start)))
    # Each is a zero of one of the eight functions: within 1e-9 m of a sign
    # change, so its value is at most its slope times 1e-9 m.
    for distance in distances:
        if distance < 1e-9 or distance > length - 1e-9:
            continue
        values, _ = eight_functions(
            source, np.array([distance - 1e-9, distance + 1e-9]), start, end
        )
        signs = np.sign(values)
        assert np.any(signs[0] != signs[1]) or np.any(values == 0.0)


# Criterion 13: missing and bad judgments


@pytest.mark.parametrize(
    ("make", "arguments", "missing"),
    [
        (
            gs.sources.oteo_trough_width,
            {"depth_volume_ratio": 0.9},
            "trough_width_parameter",
        ),
        (
            gs.sources.oteo_trough_width,
            {"trough_width_parameter": 0.5},
            "depth_volume_ratio",
        ),
        (
            gs.sources.oteo_sagaseta_trough_width,
            {"depth_volume_ratio": 0.9},
            "ground_parameter",
        ),
        (
            gs.sources.oteo_sagaseta_trough_width,
            {"ground_parameter": 1.0},
            "depth_volume_ratio",
        ),
    ],
)
def test_a_missing_judgment_raises_naming_it(make, arguments, missing):
    with pytest.raises(TypeError, match=rf"{missing} is a required design.*{missing}="):
        make(**arguments)


@pytest.mark.parametrize("value", [0, -1, math.inf, math.nan])
@pytest.mark.parametrize(
    ("make", "name", "other"),
    [
        (gs.sources.oteo_trough_width, "trough_width_parameter", "depth_volume_ratio"),
        (gs.sources.oteo_trough_width, "depth_volume_ratio", "trough_width_parameter"),
        (
            gs.sources.oteo_sagaseta_trough_width,
            "ground_parameter",
            "depth_volume_ratio",
        ),
        (
            gs.sources.oteo_sagaseta_trough_width,
            "depth_volume_ratio",
            "ground_parameter",
        ),
    ],
)
def test_a_bad_judgment_raises(make, name, other, value):
    with pytest.raises(ValueError, match=f"{name} must be positive and finite"):
        make(**{name: value, other: 0.9})


# Criterion 11: no flag about horizontal movement


@pytest.mark.parametrize(
    "width",
    [oteo(), oteo_sagaseta(), oteo(theta=0.7), oteo_sagaseta(eta=2.0, theta=1.2)],
)
def test_no_flag_mentions_horizontal_movement(width):
    movement = at(trough(width), [0.0, 5.0, 5.0], [0.0, 10.0, 19.0])
    assert movement.flags
    for flag in movement.flags:
        assert "horizontal" not in flag.reason.lower()


# Criterion 12: validity


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
def test_below_the_crown(make):
    source = trough(make(), azimuth=30.0)
    movement = at(source, [5.0, 5.0], [19.0, 10.0])
    assert list(movement.verdict) == ["outside", "within"]
    if make is oteo:
        assert movement.displacement[0, 2] == golden("0.0062002189")
    crown = at(source, 5.0, 17.0)
    np.testing.assert_array_equal(movement.displacement[0], crown.displacement[0])
    assert np.all(movement.gradient[0, :, 2] == 0)
    assert np.all(movement.hessian[0, :, 2, :] == 0)
    assert np.all(movement.hessian[0, :, :, 2] == 0)
    for axis in (1, 2, 3):
        assert np.all(np.take(movement.third_derivative[0], 2, axis=axis) == 0)
    (flag,) = without_unchecked_range(movement.flags)
    assert flag.verdict == "outside"
    assert flag.points == (0,)
    assert "(Bracegirdle et al. 1996, p. 660; applied to the width method" in (
        flag.reason
    )
    assert "Oteo et al. (2003)" in flag.reason
    assert "by garisenda" in flag.reason


POINTS = ([0.0, 5.0, 10.0], [0.0, 10.0, 16.0])


@pytest.mark.parametrize(
    ("width", "verdict"),
    [
        (oteo(theta=0.8), "within"),
        (oteo(theta=1.0), "within"),
        (oteo_sagaseta(eta=0.75), "within"),
        (oteo_sagaseta(eta=1.25), "within"),
        (oteo(k=0.4), "within"),
    ],
)
def test_within_the_ranges(width, verdict):
    movement = at(trough(width), *POINTS)
    assert list(movement.verdict) == [verdict] * 3
    assert without_unchecked_range(movement.flags) == ()


@pytest.mark.parametrize(
    ("width", "name", "value", "limit"),
    [
        (
            oteo(theta=0.79),
            "depth_volume_ratio",
            "0.79",
            "0.8 <= depth_volume_ratio <= 1",
        ),
        (
            oteo(theta=1.01),
            "depth_volume_ratio",
            "1.01",
            "0.8 <= depth_volume_ratio <= 1",
        ),
        (oteo(theta=90), "depth_volume_ratio", "90", "0.8 <= depth_volume_ratio <= 1"),
        (
            oteo_sagaseta(theta=0.79),
            "depth_volume_ratio",
            "0.79",
            "0.8 <= depth_volume_ratio <= 1",
        ),
        (
            oteo_sagaseta(eta=0.74),
            "ground_parameter",
            "0.74",
            "0.75 <= ground_parameter <= 1.25",
        ),
        (
            oteo_sagaseta(eta=1.26),
            "ground_parameter",
            "1.26",
            "0.75 <= ground_parameter <= 1.25",
        ),
    ],
)
def test_outside_the_ranges_every_point_is_flagged(width, name, value, limit):
    movement = at(trough(width), *POINTS)
    assert list(movement.verdict) == ["outside"] * 3
    (flag,) = without_unchecked_range(movement.flags)
    assert flag.verdict == "outside"
    assert flag.points == (0, 1, 2)
    assert flag.reason.startswith(f"{name} = {value} is outside the range")
    assert "Oteo et al. (2003)" in flag.reason
    assert flag.limit == limit


def test_both_out_of_range_and_below_the_crown_are_each_flagged():
    movement = at(trough(oteo_sagaseta(eta=0.5, theta=0.5)), [5.0, 5.0], [10.0, 19.0])
    assert list(movement.verdict) == ["outside", "outside"]
    crown, eta, theta = without_unchecked_range(movement.flags)
    assert crown.points == (1,)
    assert eta.reason.startswith("ground_parameter")
    assert theta.reason.startswith("depth_volume_ratio")
    assert eta.points == theta.points == (0, 1)


def test_k_is_flagged_unchecked_with_oteo_s_value_and_page():
    movement = at(trough(oteo(k=0.35)), [0.0, 5.0], [0.0, 10.0])
    (flag,) = movement.flags
    assert flag.verdict == "within"
    assert flag.points == (0, 1)
    assert flag.reason == (
        "No validity range is checked for volume loss 1 %, z0/D = 3.33 or "
        "k = 0.35, which Oteo et al. (2003) give as of the order of 0.5-0.6 "
        "from Madrid measurements (p. 59), not as a range: the sources that "
        "would set them aren't verified yet."
    )
    assert not any("checked for k" in text for text in trough(oteo()).assumptions)


def test_oteo_sagaseta_flags_volume_loss_and_cover_unchecked():
    movement = at(trough(oteo_sagaseta()), [0.0], [10.0])
    (flag,) = movement.flags
    assert flag.reason.startswith(
        "No validity range is checked for volume loss 1 % or z0/D = 3.33: "
    )


@pytest.mark.parametrize(
    "width", [oteo(theta=0.7), oteo_sagaseta(eta=2.0)], ids=["theta", "eta"]
)
def test_out_of_range_beside_the_unchecked_flag(width):
    movement = at(trough(width), *POINTS)
    out_of_range, unchecked = movement.flags
    assert out_of_range.verdict == "outside"
    assert unchecked.verdict == "within"
    assert unchecked.reason.startswith("No validity range is checked for ")
    assert list(movement.verdict) == ["outside"] * 3


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
@pytest.mark.parametrize(("offset", "depth"), [(0.0, 20.0), (2.0, 18.0)])
def test_inside_the_bore_raises(make, offset, depth):
    with pytest.raises(ValueError, match="inside the bore"):
        at(trough(make()), offset, depth)


# Criterion 14: recorded


TUNNEL_RECORDS = [entry.name for entry in tunnel().inputs]
CONSTANTS = [
    "depth_tolerance",
    "critical_distance_sampling",
    "critical_distance_tolerance",
]


@pytest.mark.parametrize(
    ("make", "argument", "name", "judgment"),
    [
        (
            gs.sources.oteo_trough_width,
            "trough_width_parameter",
            "Oteo et al. (2003), i0 = k z0",
            0.55,
        ),
        (
            gs.sources.oteo_sagaseta_trough_width,
            "ground_parameter",
            "Oteo et al. (2003), i0 after Sagaseta & Oteo (1974)",
            1.1,
        ),
    ],
)
def test_inputs_are_recorded(make, argument, name, judgment):
    width = make(
        **{
            argument: gs.Sourced(judgment, source="Basis of design"),
            "depth_volume_ratio": 0.85,
        }
    )
    source = trough(width)
    names = [entry.name for entry in source.inputs]
    assert names == [
        *TUNNEL_RECORDS,
        "volume_loss",
        "trough_width",
        argument,
        "depth_volume_ratio",
        "horizontal_movement",
        *CONSTANTS,
    ]
    records = {entry.name: entry for entry in source.inputs}
    assert records["trough_width"].value == name
    assert records["trough_width"].given_as == "method"
    for entry, value in ((argument, judgment), ("depth_volume_ratio", 0.85)):
        assert records[entry].kind == "design judgment"
        assert records[entry].value.m == value
        assert str(records[entry].value.units) == "dimensionless"
    assert records[argument].source == "Basis of design"


def test_the_method_record_cites_oteo():
    method, horizontal = trough(oteo()).method
    assert "Oteo et al. (2003)" in method.source
    assert "Fig. 13, p. 61" in method.source
    assert "Taylor (1995)" in horizontal.source
    assert "by garisenda: its source gives no horizontal movement" in (
        horizontal.source
    )
    assert "S(o, z) = theta(z) (Q / i) exp(-r^2 / 2), r = o / i" in method.equations
    assert "i0 = k z0" in method.equations
    assert "i(z) = i0 (1 - 2 z / (2 z0 + D)) = i0 (z_i - z) / z_i" in (method.equations)
    method, _ = trough(oteo_sagaseta()).method
    assert "after Sagaseta & Oteo (1974)" in method.source
    assert "Oteo et al. (2003)" in method.source
    assert "Díez Rubio & Oteo Mazo (2014)" in method.source
    assert "p. 61" in method.source
    assert "i0 = eta D (0.52 z0 / D - 0.21)" in method.equations


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
def test_the_assumptions(make):
    assumptions = " ".join(trough(make()).assumptions)
    for text in (
        "developed for Madrid's ground",
        "theta's choice isn't explained",
        "a step at the surface",
        "Fig. 13 as printed would scale the surface trough",
        "sqrt(2 pi) where Oteo et al. (2003) print its rounded value 2.5",
        "Horizontal movement is garisenda's: constant volume (Taylor 1995) "
        "applied to Oteo et al. (2003)'s settlement at depth, which gives none.",
        "Mair & Taylor 1997, p. 2362",
        "theta V_L A below it",
    ):
        assert text in assumptions
    if make is oteo_sagaseta:
        assert "H_p <= 1-1.5 D" in assumptions


# Criterion 10: the checks work on Oteo's trough, with their figures


def level_asset_vertices(angle):
    """Plan ends of a 60 m asset crossing the axis at an angle to the normal."""
    t, n = np.array(tunnel().tangent), np.array(tunnel().normal)
    a = math.radians(angle)
    direction = math.cos(a) * n + math.sin(a) * t
    return -30.0 * direction, 30.0 * direction


GEOMETRIES = {"perpendicular": 0.0, "45 degrees": 45.0}


def pipe(angle):
    start, end = level_asset_vertices(angle)
    return gs.utilities.Utility(
        utility_id="W-1", vertices=[(*start, 10.0), (*end, 10.0)], diameter=0.3
    )


def wall(angle):
    start, end = level_asset_vertices(angle)
    return gs.buildings.Building(
        building_id="B-1",
        vertices=[tuple(start), tuple(end)],
        foundation_depth=10.0,
        height=8.0,
    )


CHECKS = {
    "continuous pipe": (pipe, continuous_check),
    "jointed pipe": (pipe, jointed_check),
    "building": (wall, building_check),
}


@pytest.mark.parametrize("make", [oteo, oteo_sagaseta])
@pytest.mark.parametrize("geometry", GEOMETRIES)
@pytest.mark.parametrize("name", CHECKS)
def test_the_checks_work(name, geometry, make):
    import matplotlib as mpl
    import matplotlib.pyplot as plt

    asset, run = CHECKS[name]
    profile = gs.movement_profile(
        asset(GEOMETRIES[geometry]), trough(make()), spacing=1.0
    )
    assert profile.validity == "within"
    result = run(profile)
    # A foundation 10 m down is outside the building method's own range
    # (z_f/z0 < 0.2), flagged by the check, not the trough.
    if name == "building":
        (flag,) = without_unchecked_range(result.warnings)
        assert flag.limit.startswith("z_f/z0 < 0.2")
    else:
        assert result.validity == "within"
    assert len(result.checks)
    assert result.checks["value"].notna().all()
    before = dict(mpl.rcParams)
    fig, axs = gs.plot.profile(result)
    assert dict(mpl.rcParams) == before
    assert all(any(line.get_gid() for line in ax.get_lines()) for ax in np.ravel(axs))
    plt.close(fig)


# Criterion 16: the linear width is removed

ROOT = Path(__file__).resolve().parents[2]
REMOVED = "linear" + "_trough_width"  # split, so this file doesn't name it


def test_the_linear_width_is_removed():
    assert not hasattr(gs.sources, REMOVED)
    assert REMOVED not in gs.sources.__all__
    named = [
        str(path.relative_to(ROOT))
        for folder in ("src", "docs/site", "tests")
        for path in (ROOT / folder).rglob("*")
        if path.is_file()
        and path.suffix in {".py", ".md", ".txt", ".toml", ".yml"}
        and REMOVED in path.read_text(encoding="utf-8")
    ]
    assert named == []
