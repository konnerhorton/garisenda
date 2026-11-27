"""Loganathan & Poulos (1998)'s source against the spec's hand values.

The acceptance criteria of `docs/work/loganathan-poulos.md`: hand calculations
from Eqs. 10 and 12 as printed, with eps0 in place of (4gR + g^2)/(4R^2), on a
tunnel with H = 20 m, D = 6 m, eps0 = 1 %, nu = 0.5 and beta = 45 deg.
"""

import math
from decimal import Decimal

import numpy as np
import pytest
from doubles import building_check, continuous_check, eight_functions, jointed_check

import garisenda as gs

u = gs.units
H, D = 20.0, 6.0
R = D / 2
AZIMUTHS = [0.0, 30.0]


def golden(text):
    """A hand value printed to 8 figures, and its tolerance.

    The equations are closed form, so each value is checked to 1e-9 relative
    plus half a unit in its last printed digit.
    """
    value = Decimal(text)
    half_unit = float(Decimal(5).scaleb(value.as_tuple().exponent - 1))
    return pytest.approx(float(value), rel=0, abs=half_unit + 1e-9 * abs(float(value)))


def tunnel(azimuth=0.0, axis_depth=H, diameter=D):
    return gs.sources.IdealizedTunnel(
        reference_point=(0, 0),
        azimuth=azimuth * u.degree,
        diameter=diameter,
        axis_depth=axis_depth,
    )


def source(azimuth=0.0, *, nu=0.5, beta=45.0, ground_loss=1.0, **geometry):
    return gs.sources.loganathan_poulos(
        tunnel(azimuth, **geometry),
        equivalent_ground_loss=ground_loss * u.percent,
        poisson_ratio=nu,
        limit_angle=beta * u.degree,
    )


def at(field, offset, depth, station=0.0):
    """Evaluate at a station and offset from the tunnel's reference point."""
    t = field.tunnel
    offset = np.atleast_1d(np.asarray(offset, dtype=float))
    x = t.reference_x + station * t.tangent[0] + offset * t.normal[0]
    y = t.reference_y + station * t.tangent[1] + offset * t.normal[1]
    return field.evaluate(x=x, y=y, depth=np.broadcast_to(depth, offset.shape))


def normal_part(field, movement):
    return movement.displacement @ np.array([*field.tunnel.normal, 0.0])


# Criterion 1: settlement and horizontal movement. (o, z, S, u_n)
CASES = [
    (0.0, 0.0, "0.009", "0"),
    (5.0, 0.0, "0.0079357873", "-0.0019839468"),
    (10.0, 0.0, "0.0055467461", "-0.002773373"),
    (0.0, 10.0, "0.011781816", "0"),
    (5.0, 10.0, "0.0094293153", "-0.0027243009"),
    (0.0, 16.0, "0.017504074", "0"),
    (5.0, 16.0, "0.0080306174", "-0.0064591098"),
    (5.0, 20.0, "0.0020500243", "-0.0083322276"),
    (0.0, 25.0, "-0.0046876528", "0"),
    (10.0, 30.0, "-0.00013897587", "-0.00066013537"),
]


@pytest.mark.parametrize("azimuth", AZIMUTHS)
@pytest.mark.parametrize(("offset", "depth", "settlement", "horizontal"), CASES)
def test_settlement_and_horizontal_movement(
    azimuth, offset, depth, settlement, horizontal
):
    field = source(azimuth)
    movement = at(field, offset, depth, station=12.5)
    assert movement.displacement[0, 2] == golden(settlement)
    assert normal_part(field, movement)[0] == golden(horizontal)


@pytest.mark.parametrize(("offset", "depth", "settlement", "horizontal"), CASES)
def test_mirrored_offset(offset, depth, settlement, horizontal):
    """S is even in the offset and u_n odd, so movement is toward the axis."""
    field = source()
    movement = at(field, -offset, depth)
    assert movement.displacement[0, 2] == golden(settlement)
    assert -normal_part(field, movement)[0] == golden(horizontal)


def test_over_the_axis_at_the_surface_exactly():
    # S(0, 0) = 4 (1 - nu) R^2 eps0 / H.
    assert at(source(), 0.0, 0.0).displacement[0, 2] == pytest.approx(
        4 * 0.5 * R**2 * 0.01 / H, rel=1e-15
    )


# Criterion 2: nu and beta


def test_poisson_ratio():
    field = source(nu=0.3)
    assert at(field, 0.0, 0.0).displacement[0, 2] == golden("0.0126")
    movement = at(field, 5.0, 10.0)
    assert movement.displacement[0, 2] == golden("0.011270395")
    assert normal_part(field, movement)[0] == golden("-0.0030311475")


@pytest.mark.parametrize(
    ("depth", "settlement", "horizontal"),
    [
        (0.0, "0.0082668215", "-0.0020667054"),
        (10.0, "0.0098226507", "-0.0028379426"),
    ],
)
def test_limit_angle(depth, settlement, horizontal):
    field = source(beta=30.0)
    assert field.reach == golden("37.641016")
    movement = at(field, 5.0, depth)
    assert movement.displacement[0, 2] == golden(settlement)
    assert normal_part(field, movement)[0] == golden(horizontal)


# Criterion 3: Eq. 8 with /(4R^2) is Eq. 10 at the surface


@pytest.mark.parametrize("nu", [0.5, 0.3])
@pytest.mark.parametrize("beta", [45.0, 30.0])
def test_eq_8_corrected_is_eq_10_at_the_surface(nu, beta):
    field = source(nu=nu, beta=beta)
    offsets = np.array([0.0, 5.0, 10.0, 30.0])
    expected = (
        4
        * (1 - nu)
        * R**2
        * 0.01
        * H
        / (H**2 + offsets**2)
        * np.exp(-field.surface_decay * offsets**2)
    )
    np.testing.assert_allclose(
        at(field, offsets, 0.0).displacement[:, 2], expected, rtol=1e-12, atol=0
    )


# Criterion 5: the width


def test_width_is_eq_9():
    field = source()
    assert field.width_at(0.0) == golden("10.195534")
    assert field.width_at(18.0) == golden("10.195534")
    np.testing.assert_array_equal(
        field.width_at(np.array([0.0, 10.0, 30.0])), np.full(3, field.width)
    )
    assert field.width == pytest.approx(3 * 1.15 * (20 / 6) ** 0.9, rel=1e-15)


def test_width_scales_with_the_limit_angle():
    assert source(beta=30.0).width_at(5.0) == golden("16.685663")


# Criterion 9: the surface volume


@pytest.mark.parametrize(
    ("nu", "beta", "ratio"),
    [(0.5, 45.0, "0.84355601"), (0.3, 45.0, "1.1809784"), (0.5, 30.0, "1.1143393")],
)
def test_surface_volume(nu, beta, ratio):
    field = source(nu=nu, beta=beta)
    assert field.surface_volume_loss / 0.01 == golden(ratio)
    offsets = np.linspace(-2000.0, 2000.0, 400001)
    settlement = at(field, offsets, 0.0).displacement[:, 2]
    # The trapezoid rule by hand: numpy.trapz is gone from numpy 2.4 and
    # numpy.trapezoid is newer than numpy's floor.
    area = float(np.sum((settlement[1:] + settlement[:-1]) * np.diff(offsets)) / 2)
    assert area == pytest.approx(field.surface_volume_loss * math.pi * R**2, rel=1e-8)


def test_surface_volume_in_m2():
    assert source().surface_volume_loss * math.pi * R**2 == golden("0.23850984")


def test_surface_volume_is_an_assumption():
    assumptions = source().assumptions
    assert (
        "The surface settlement volume is 0.844 % of the tunnel's area, for an "
        "equivalent ground loss of 1 %." in assumptions
    )


def test_surface_volume_at_a_steep_limit_angle_is_finite():
    # e^(a H^2) overflows here; the asymptotic series takes over.
    steep = source(beta=89.9)
    nearly = source(beta=89.0)
    assert math.isfinite(steep.surface_volume_loss)
    assert 0 < steep.surface_volume_loss < nearly.surface_volume_loss


# Criterion 11: missing and bad judgments

JUDGMENTS = {
    "equivalent_ground_loss": 1 * u.percent,
    "poisson_ratio": 0.5,
    "limit_angle": 45 * u.degree,
}


@pytest.mark.parametrize("name", list(JUDGMENTS))
def test_a_missing_judgment_says_how_to_set_it(name):
    given = {key: value for key, value in JUDGMENTS.items() if key != name}
    with pytest.raises(TypeError, match=f"{name} is a required design judgment") as e:
        gs.sources.loganathan_poulos(tunnel(), **given)
    assert f"{name}=" in str(e.value)


@pytest.mark.parametrize(
    ("name", "example"),
    [
        ("equivalent_ground_loss", "gs.units.percent"),
        ("limit_angle", "gs.units.degree"),
    ],
)
def test_a_plain_number_is_refused(name, example):
    given = {**JUDGMENTS, name: 1.0}
    with pytest.raises(TypeError, match=f"{name} needs a pint quantity") as e:
        gs.sources.loganathan_poulos(tunnel(), **given)
    assert example in str(e.value)


def test_poisson_ratio_takes_a_plain_number_or_a_dimensionless_quantity():
    plain = gs.sources.loganathan_poulos(tunnel(), **JUDGMENTS)
    quantity = gs.sources.loganathan_poulos(
        tunnel(), **{**JUDGMENTS, "poisson_ratio": 0.5 * u.dimensionless}
    )
    assert plain.poisson_ratio == quantity.poisson_ratio == 0.5


BAD = [
    ("equivalent_ground_loss", 0 * u.percent),
    ("equivalent_ground_loss", -1 * u.percent),
    ("equivalent_ground_loss", 100 * u.percent),
    ("equivalent_ground_loss", math.nan * u.percent),
    ("equivalent_ground_loss", math.inf * u.percent),
    ("poisson_ratio", -0.01),
    ("poisson_ratio", 0.51),
    ("poisson_ratio", math.nan),
    ("poisson_ratio", math.inf),
    ("limit_angle", 0 * u.degree),
    ("limit_angle", 90 * u.degree),
    ("limit_angle", -10 * u.degree),
    ("limit_angle", math.nan * u.degree),
    ("limit_angle", math.inf * u.degree),
]


@pytest.mark.parametrize(("name", "value"), BAD)
def test_out_of_range_raises(name, value):
    with pytest.raises(ValueError, match=name):
        gs.sources.loganathan_poulos(tunnel(), **{**JUDGMENTS, name: value})


@pytest.mark.parametrize("nu", [0.0, 0.5])
def test_poisson_ratio_limits_are_allowed(nu):
    gs.sources.loganathan_poulos(tunnel(), **{**JUDGMENTS, "poisson_ratio": nu})


# Criterion 17: a segment at an angle to the tunnel


def test_at_an_angle_to_the_tunnel():
    field = source(azimuth=30.0)
    t = field.tunnel
    # A level segment at z = 10 m at 45 deg to the tunnel; its point at o = 5 m.
    direction = np.array(t.tangent) * math.cos(math.pi / 4) + np.array(
        t.normal
    ) * math.sin(math.pi / 4)
    start = np.array([t.reference_x, t.reference_y]) - 20 * direction
    distance = 20 + 5 / math.sin(math.pi / 4)
    x, y = start + distance * direction
    movement = field.evaluate(x=x, y=y, depth=10.0)
    _, offset = t.station_offset(x=x, y=y)
    assert float(offset) == pytest.approx(5.0, abs=1e-12)
    assert movement.displacement[0, 2] == golden("0.0094293153")
    horizontal = normal_part(field, movement)[0]
    assert horizontal == golden("-0.0027243009")
    np.testing.assert_allclose(
        movement.displacement[0, :2], horizontal * np.array(t.normal), rtol=1e-15
    )


# Criterion 6: the feature length. The tunnel has azimuth 0, so the offset is x.


@pytest.mark.parametrize(
    ("depth", "length"), [(0.0, "10.195534"), (10.0, "10"), (16.0, "4")]
)
def test_feature_length_on_level_segments(depth, length):
    field = source()
    start, end = (-50.0, 3.0, depth), (50.0, 3.0, depth)
    assert field.feature_length(start=start, end=end) == golden(length)
    assert field.feature_length(start=end, end=start) == golden(length)


def test_feature_length_on_a_segment_that_changes_depth():
    field = source()
    start, end = np.array([-10.0, -10.0, 4.0]), np.array([10.0, 10.0, 16.0])
    s = np.linspace(0.0, 1.0, 1_000_001)[:, None]
    points = start + s * (end - start)
    least = float(np.min(np.hypot(points[:, 0], points[:, 2] - H)))
    assert least < field.width
    assert field.feature_length(start=start, end=end) == pytest.approx(
        least, rel=0, abs=1e-9
    )


def test_feature_length_ends_at_the_nearer_end():
    # The nearest point of the line is past the end, so the end counts.
    field = source()
    assert field.feature_length(
        start=(-30.0, 0.0, 16.0), end=(-8.0, 0.0, 16.0)
    ) == pytest.approx(math.hypot(8.0, 4.0), rel=1e-15)


def test_feature_length_parallel_to_the_tunnel():
    assert source().feature_length(
        start=(5.0, -40.0, 16.0), end=(5.0, 40.0, 16.0)
    ) == pytest.approx(math.hypot(5.0, 4.0), rel=1e-15)


# Criterion 7: the trough's extent


def test_trough_extent_on_a_level_segment():
    extent = source().trough_extent(
        start=(-50.0, 0.0, 5.0), end=(50.0, 0.0, 5.0), multiple=2.5
    )
    assert extent[0] == golden("24.511166")
    assert extent[1] == golden("75.488834")


def test_trough_extent_on_a_segment_that_changes_depth():
    # The same offsets, +-2.5 i: distances along the longer segment scale by
    # its length over its length in plan.
    extent = source().trough_extent(
        start=(-50.0, 0.0, 2.0), end=(50.0, 0.0, 12.0), multiple=2.5
    )
    scale = math.hypot(100.0, 10.0) / 100.0
    assert extent[0] / scale == golden("24.511166")
    assert extent[1] / scale == golden("75.488834")


@pytest.mark.parametrize(("offset", "within"), [(10.0, True), (30.0, False)])
def test_trough_extent_parallel_to_the_tunnel(offset, within):
    extent = source().trough_extent(
        start=(offset, -40.0, 5.0), end=(offset, 40.0, 8.0), multiple=2.5
    )
    if within:
        assert extent == (0.0, pytest.approx(math.hypot(80.0, 3.0), rel=1e-15))
    else:
        assert extent is None


def test_trough_extent_needs_a_positive_multiple():
    with pytest.raises(ValueError, match="multiple"):
        source().trough_extent(
            start=(-50.0, 0.0, 5.0), end=(50.0, 0.0, 5.0), multiple=0
        )


# Criterion 8: critical distances

SEGMENTS = {
    "perpendicular at 10 m": ((-40.0, 0.0, 10.0), (40.0, 0.0, 10.0)),
    "45 degrees at 10 m": ((-30.0, -30.0, 10.0), (30.0, 30.0, 10.0)),
    "changing depth": ((-10.0, -10.0, 4.0), (10.0, 10.0, 16.0)),
}


@pytest.mark.parametrize("segment", sorted(SEGMENTS))
def test_critical_distances_against_dense_sampling(segment):
    field = source()
    start, end = SEGMENTS[segment]
    distances = field.critical_distances(start=start, end=end)
    length = float(np.linalg.norm(np.subtract(end, start)))
    dense = np.linspace(0.0, length, math.ceil(length / (field.width / 200)) + 1)
    values, scales = eight_functions(field, dense, start, end)
    band = 1e-10 * scales
    sign = np.sign(values)
    changes = (sign[:-1] != sign[1:]) & ~(
        (np.abs(values[:-1]) < band) & (np.abs(values[1:]) < band)
    )
    left, _ = np.nonzero(changes)
    assert left.size  # the test has something to check
    for k in left:
        between = (distances >= dense[k] - 1e-9) & (distances <= dense[k + 1] + 1e-9)
        assert between.any(), f"a sign change at {dense[k]:.6g} m is missed"
    # Each returned distance is a zero of one of the eight functions.
    at_found, _ = eight_functions(field, distances, start, end)
    assert np.all(np.min(np.abs(at_found) / scales, axis=1) < 1e-9)


def test_critical_distances_over_the_axis():
    # Settlement peaks and horizontal movement changes sign over the axis.
    distances = source().critical_distances(
        start=(-40.0, 0.0, 10.0), end=(40.0, 0.0, 10.0)
    )
    assert np.min(np.abs(distances - 40.0)) < 1e-9


# Criterion 10: validity


def utility(field, depth=10.0, start=-40.0, end=40.0):
    return gs.utilities.perpendicular_utility(
        field.tunnel,
        utility_id="W-1",
        station=0,
        start_offset=start,
        end_offset=end,
        depth=depth,
        elevation_reference="axis",
        diameter=0.3,
    )


def test_every_point_is_within_with_one_flag_naming_the_cases():
    movement = at(source(), [0.0, 5.0, 10.0], [0.0, 16.0, 30.0])
    assert list(movement.verdict) == ["within"] * 3
    (flag,) = movement.flags
    assert flag.verdict == "within"
    assert flag.points == (0, 1, 2)
    assert "state no range of depth, ground loss or H/D" in flag.reason
    assert "H/D from 1.25 to 7.10" in flag.reason
    assert "0.8 % to 13.7 %" in flag.reason


@pytest.mark.parametrize(("offset", "depth"), [(0.0, 18.0), (2.9, 20.0)])
def test_inside_the_bore_raises(offset, depth):
    with pytest.raises(ValueError, match="inside the bore"):
        at(source(), offset, depth)


def test_above_the_surface_raises():
    with pytest.raises(ValueError, match="above the ground surface"):
        at(source(), 5.0, -0.01)


@pytest.mark.parametrize("ratio", [0.6, 10.0])
def test_outside_the_cases_h_over_d_is_within(ratio):
    field = source(axis_depth=ratio * D)
    # +-90 m: at H/D = 10, i is 27.4 m, and the utility reaches past 3 i.
    result = gs.movement_profile(
        utility(field, depth=0.5, start=-90.0, end=90.0), field, spacing=1.0
    )
    assert result.validity == "within"


# Criterion 12: the presets on a source


def test_presets_are_recorded_and_their_caveats_join_the_assumptions():
    field = gs.sources.loganathan_poulos(
        tunnel(),
        equivalent_ground_loss=1 * u.percent,
        poisson_ratio=gs.presets.undrained_poisson_ratio(),
        limit_angle=gs.presets.clay_limit_angle(),
    )
    assert field.poisson_ratio == 0.5
    assert field.limit_angle == pytest.approx(math.pi / 4, rel=1e-15)
    records = {record.name: record for record in field.inputs}
    assert records["poisson_ratio"].source == (
        "gs.presets.undrained_poisson_ratio(): Loganathan & Poulos (1998), p. 854"
    )
    assert records["limit_angle"].source == (
        "gs.presets.clay_limit_angle(): Loganathan & Poulos (1998), p. 848, after "
        "Cording & Hansmire (1975)"
    )
    result = gs.movement_profile(utility(field), field, spacing=1.0)
    for preset in (gs.presets.undrained_poisson_ratio(), gs.presets.clay_limit_angle()):
        (caveat,) = preset.caveats
        assert result.assumptions.count(caveat) == 1


# Criterion 15: what is recorded


def test_inputs_are_recorded_with_their_kinds():
    records = {record.name: record for record in source().inputs}
    ground_loss = records["equivalent_ground_loss"]
    assert ground_loss.kind == "design judgment"
    assert ground_loss.value.to("dimensionless").magnitude == pytest.approx(0.01)
    assert records["poisson_ratio"].kind == "ground parameter"
    assert records["poisson_ratio"].given_as == "plain number, read as dimensionless"
    assert records["limit_angle"].kind == "design judgment"
    assert records["limit_angle"].value.to("degree").magnitude == pytest.approx(45.0)
    for name in (
        "depth_tolerance",
        "critical_distance_sampling",
        "critical_distance_tolerance",
    ):
        assert records[name].kind == "constant or setting"


def test_the_method_cites_eqs_6_10_and_12():
    (method,) = source().method
    assert method.name == "Loganathan & Poulos (1998)"
    assert "Eq. 10, p. 850" in method.source
    assert "Eq. 12, p. 850" in method.source
    assert "Eq. 6 and Fig. 4" in method.source


def test_the_assumptions():
    text = " ".join(source().assumptions)
    for part in (
        "Clay, undrained and short term",
        "less satisfactory for layered and sandy ground",
        "not the surface volume loss",
        "Eq. 8 of Loganathan & Poulos (1998) is misprinted",
        "H cot(beta) + R",
        "it isn't the inflection point of the trough at depth",
        "The surface settlement volume is",
        "Plane strain",
    ):
        assert part in text


# Criterion 14: the checks work on the source, with their figures


def level_asset_vertices(angle, near=-30.0, far=30.0):
    """Plan ends of a level asset at an angle to the tunnel's normal.

    The ends are at distances `near` and `far` from the point over the axis.
    """
    t, n = np.array(tunnel().tangent), np.array(tunnel().normal)
    a = math.radians(angle)
    direction = math.cos(a) * n + math.sin(a) * t
    return near * direction, far * direction


def pipe(angle, depth=10.0, near=-30.0, far=30.0):
    start, end = level_asset_vertices(angle, near, far)
    return gs.utilities.Utility(
        utility_id="W-1", vertices=[(*start, depth), (*end, depth)], diameter=0.3
    )


def wall(angle):
    start, end = level_asset_vertices(angle)
    return gs.buildings.Building(
        building_id="B-1",
        vertices=[tuple(start), tuple(end)],
        foundation_depth=10.0,
        height=8.0,
    )


ASSETS = {
    "perpendicular at 10 m": lambda: pipe(0.0),
    # Long enough that no end stops short of a critical point (+-30 m would).
    "45 degrees at 10 m": lambda: pipe(45.0, near=-35.0, far=35.0),
    # Beside the bore, below the crown, from 4 m off the axis outward.
    "beside the bore at 20 m": lambda: pipe(0.0, depth=20.0, near=4.0, far=40.0),
    "45 degrees beside the bore": lambda: pipe(45.0, depth=20.0, near=6.0, far=40.0),
}
CHECKS = [
    (asset, run) for asset in ASSETS for run in ("continuous pipe", "jointed pipe")
] + [("wall perpendicular", "building"), ("wall at 45 degrees", "building")]
RUNS = {
    "continuous pipe": continuous_check,
    "jointed pipe": jointed_check,
    "building": building_check,
}
WALLS = {
    "wall perpendicular": lambda: wall(0.0),
    "wall at 45 degrees": lambda: wall(45.0),
}


@pytest.mark.parametrize(("asset", "check"), CHECKS)
def test_the_checks_work(asset, check):
    import matplotlib as mpl
    import matplotlib.pyplot as plt

    field = source()
    make = ASSETS.get(asset) or WALLS[asset]
    profile = gs.movement_profile(make(), field, spacing=1.0)
    assert profile.validity == "within"
    result = RUNS[check](profile)
    checks = result.checks.set_index("check")
    assert len(checks)
    # Beside the bore, a pipe on one side of the axis is in tension only, so
    # axial compression has no value of its sign: NaN, and it passes, as the
    # checks document.
    missing = checks.index[checks["value"].isna()].tolist()
    assert missing == (["axial_compression"] if "bore" in asset else [])
    assert all(checks.loc[name, "passes"] for name in missing)
    # The building method's own range (z_f/z0 < 0.2) is the check's, not the
    # source's; the source flags nothing worse than within.
    if check != "building":
        assert result.validity == "within"
    assert all(
        flag.verdict == "within"
        for flag in result.warnings
        if "Loganathan" in flag.reason
    )
    before = dict(mpl.rcParams)
    fig, axs = gs.plot.profile(result)
    assert dict(mpl.rcParams) == before
    assert all(any(line.get_gid() for line in ax.get_lines()) for ax in np.ravel(axs))
    plt.close(fig)


def test_the_surface_volume_assumption_is_in_the_result():
    field = source()
    result = continuous_check(gs.movement_profile(pipe(0.0), field, spacing=1.0))
    assert any(
        text.startswith("The surface settlement volume is 0.844 %")
        for text in result.assumptions
    )
