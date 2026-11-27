"""Horizontal movement as a named method, against the horizontal-movement spec's ACs."""

import pathlib

import numpy as np
import pytest

import garisenda as gs

u = gs.units

TUNNEL = gs.sources.IdealizedTunnel(
    reference_point=(3.0, -2.0), azimuth=30 * u.degree, diameter=6.0, axis_depth=20.0
)

WIDTHS = {
    "mair": gs.sources.mair_trough_width,
    "oteo": lambda: gs.sources.oteo_trough_width(
        trough_width_parameter=0.5, depth_volume_ratio=0.9
    ),
    "oteo_sagaseta": lambda: gs.sources.oteo_sagaseta_trough_width(
        ground_parameter=1.0, depth_volume_ratio=0.9
    ),
}

# The fields as garisenda gave them before horizontal movement became a method,
# at 60 points around an oblique tunnel (10 at the surface, 40 above the crown,
# 10 below it outside the bore): saved from the code at commit 7dd6e88.
FROZEN = (
    pathlib.Path(__file__).parent / "data" / "fields_before_horizontal_movement.npz"
)
# The copy was saved on numpy 2 on Linux. numpy 1.26 (the floor) and the math
# libraries of macOS and Windows round a few values differently, by 2 ulp at
# most (a relative 4e-16 seen in CI), so a few ulp are allowed everywhere.
ROUNDING = 1e-15
FIELDS = ("displacement", "gradient", "hessian", "third_derivative")


def at_depth(horizontal_movement, width="mair"):
    return gs.sources.transverse_trough(
        TUNNEL,
        volume_loss=1 * u.percent,
        trough_width=WIDTHS[width](),
        horizontal_movement=horizontal_movement,
    )


def at_surface(horizontal_movement):
    return gs.sources.transverse_surface_trough(
        TUNNEL,
        volume_loss=1 * u.percent,
        trough_width_parameter=0.5,
        horizontal_movement=horizontal_movement,
    )


# AC 1: required, keyword-only, explained.


@pytest.mark.parametrize(
    ("function", "arguments", "how"),
    [
        (
            gs.sources.transverse_trough,
            {"trough_width": gs.sources.mair_trough_width()},
            r"horizontal_movement=gs\.sources\.constant_volume\(\)",
        ),
        (
            gs.sources.transverse_surface_trough,
            {"trough_width_parameter": 0.5},
            r"horizontal_movement=gs\.sources\.toward_axis\(\)",
        ),
    ],
)
def test_missing_method_is_explained(function, arguments, how):
    with pytest.raises(
        TypeError,
        match=r"missing horizontal_movement\. horizontal_movement is a required "
        r"design judgment with no default: the settlement trough alone doesn't "
        rf"give the horizontal movement.*{how}",
    ):
        function(TUNNEL, volume_loss=1 * u.percent, **arguments)


def test_method_by_position_is_refused():
    with pytest.raises(TypeError):
        gs.sources.transverse_surface_trough(
            TUNNEL, 1 * u.percent, 0.5, gs.sources.toward_axis()
        )
    with pytest.raises(TypeError):
        gs.sources.transverse_trough(
            TUNNEL,
            1 * u.percent,
            gs.sources.mair_trough_width(),
            gs.sources.constant_volume(),
        )


# AC 2: which methods each source accepts.


def test_trough_at_depth_refuses_toward_the_axis():
    with pytest.raises(
        TypeError,
        match=r"transverse_trough doesn't take the horizontal movement method "
        r"\"toward the axis \(O'Reilly & New 1982\)\": .*"
        r"horizontal_movement=gs\.sources\.constant_volume\(\)",
    ):
        at_depth(gs.sources.toward_axis())


def test_surface_trough_refuses_constant_volume_and_says_why():
    with pytest.raises(
        TypeError,
        match=r"transverse_surface_trough doesn't take the horizontal movement "
        r"method 'constant volume \(Taylor 1995\)': constant volume needs the "
        r"trough's change with depth, which the surface trough doesn't have\. "
        r"Use horizontal_movement=gs\.sources\.toward_axis\(\), or "
        r"gs\.sources\.transverse_trough",
    ):
        at_surface(gs.sources.constant_volume())


@pytest.mark.parametrize(
    "value", ["constant volume", 1.0, gs.sources.mair_trough_width()]
)
@pytest.mark.parametrize("make", [at_depth, at_surface])
def test_a_non_method_is_refused(make, value):
    with pytest.raises(TypeError, match="horizontal_movement must be a method"):
        make(value)


@pytest.mark.parametrize(
    ("make", "method"),
    [(at_depth, gs.sources.constant_volume), (at_surface, gs.sources.toward_axis)],
)
def test_a_sourced_method_keeps_its_source(make, method):
    source = make(gs.Sourced(method(), source="Basis of design, section 4"))
    records = {entry.name: entry for entry in source.inputs}
    entry = records["horizontal_movement"]
    assert entry.value == method().name
    assert entry.kind == "design judgment"
    assert entry.given_as == "method"
    assert entry.source == "Basis of design, section 4"


# AC 3: the field is today's, and the method is on the result.


def frozen():
    with np.load(FROZEN) as data:
        return {name: data[name] for name in data.files}


@pytest.mark.parametrize("width", list(WIDTHS))
def test_trough_at_depth_is_unchanged_with_constant_volume(width):
    data = frozen()
    movement = at_depth(gs.sources.constant_volume(), width).evaluate(
        x=data["x"], y=data["y"], depth=data["depth"]
    )
    for field in FIELDS:
        np.testing.assert_allclose(
            getattr(movement, field), data[f"{width}_{field}"], rtol=ROUNDING, atol=0
        )


def test_surface_trough_is_unchanged_with_toward_the_axis():
    data = frozen()
    movement = at_surface(gs.sources.toward_axis()).evaluate(
        x=data["x"], y=data["y"], depth=data["depth"]
    )
    for field in FIELDS:
        np.testing.assert_allclose(
            getattr(movement, field), data[f"surface_{field}"], rtol=ROUNDING, atol=0
        )


def test_the_methods_are_named():
    assert gs.sources.constant_volume().name == "constant volume (Taylor 1995)"
    assert gs.sources.toward_axis().name == "toward the axis (O'Reilly & New 1982)"
    assert isinstance(gs.sources.constant_volume(), gs.sources.HorizontalMovement)


@pytest.mark.parametrize("width", list(WIDTHS))
def test_constant_volume_is_on_the_result(width):
    source = at_depth(gs.sources.constant_volume(), width)
    utility = gs.utilities.perpendicular_utility(
        TUNNEL,
        utility_id="W1",
        station=0,
        start_offset=-30,
        end_offset=30,
        diameter=0.3,
        elevation_reference="axis",
        depth=2,
    )
    result = gs.movement_profile(utility, source, spacing=1 * u.m)
    records = {entry.name: entry for entry in result.inputs}
    assert records["horizontal_movement"].value == "constant volume (Taylor 1995)"
    horizontal = next(m for m in result.method if m.name.startswith("Horizontal"))
    assert horizontal.name == "Horizontal movement, constant volume (Taylor 1995)"
    assert "u_n(o, z) = -c1 r S" in horizontal.equations
    assert "Taylor (1995), Tunnelling in soft ground in the UK, p. 125" in (
        horizontal.source
    )
    assert any(
        text.startswith("Constant volume (undrained)") for text in result.assumptions
    )
    by_garisenda = "by garisenda: its source gives no horizontal movement"
    oteo = width != "mair"
    assert (by_garisenda in horizontal.source) == oteo
    assert (
        any("Horizontal movement is garisenda's" in text for text in result.assumptions)
        == oteo
    )


def test_toward_the_axis_is_on_the_result():
    source = at_surface(gs.sources.toward_axis())
    records = {entry.name: entry for entry in source.inputs}
    assert (
        records["horizontal_movement"].value == "toward the axis (O'Reilly & New 1982)"
    )
    _, horizontal = source.method
    assert (
        horizontal.name == "Horizontal movement, toward the axis (O'Reilly & New 1982)"
    )
    assert horizontal.equations == ("u_n(o) = -(o / z0) S(o)",)
    assert "🔬 O'Reilly & New (1982)" in horizontal.source
    assert "Ground moves toward the tunnel axis, which sets horizontal movement." in (
        source.assumptions
    )


# AC 2 and AC 4: None, no horizontal movement.

NOT_GIVEN = (
    "Horizontal movement not given (horizontal_movement=None): the trough gives "
    "settlement only; profile values that depend on it are NaN, and checks that "
    "need them are not determined."
)


@pytest.mark.parametrize("make", [at_depth, at_surface])
@pytest.mark.parametrize("source", [None, "Basis of design, section 4"])
def test_none_is_recorded_as_a_judgment(make, source):
    value = None if source is None else gs.Sourced(None, source=source)
    trough = make(value)
    assert trough.horizontal_movement is None
    entry = {entry.name: entry for entry in trough.inputs}["horizontal_movement"]
    assert (entry.value, entry.kind, entry.given_as) == (
        "none",
        "design judgment",
        "none",
    )
    assert entry.source == source
    assert not any(m.name.startswith("Horizontal") for m in trough.method)
    assert any(
        text.startswith("Horizontal movement isn't given")
        for text in (trough.assumptions)
    )
    assert not any("Constant volume" in text for text in trough.assumptions)
    assert not any("toward the tunnel axis" in text for text in trough.assumptions)


def test_none_drops_oteo_s_constant_volume_note():
    trough = at_depth(None, "oteo")
    assert not any(
        "Horizontal movement is garisenda's" in text for text in (trough.assumptions)
    )


@pytest.mark.parametrize("make", [at_depth, at_surface])
def test_the_missing_message_offers_none(make):
    function = (
        gs.sources.transverse_trough
        if make is at_depth
        else gs.sources.transverse_surface_trough
    )
    arguments = (
        {"trough_width": gs.sources.mair_trough_width()}
        if make is at_depth
        else {"trough_width_parameter": 0.5}
    )
    with pytest.raises(TypeError, match=r"Or write horizontal_movement=None for none"):
        function(TUNNEL, volume_loss=1 * u.percent, **arguments)


def none_cases():
    cases = [
        (
            f"depth-{width}",
            lambda w=width: at_depth(None, w),
            lambda w=width: at_depth(gs.sources.constant_volume(), w),
        )
        for width in WIDTHS
    ]
    cases.append(
        (
            "surface",
            lambda: at_surface(None),
            lambda: at_surface(gs.sources.toward_axis()),
        )
    )
    return cases


@pytest.mark.parametrize(("name", "without", "with_method"), none_cases())
def test_none_gives_nan_horizontal_rows(name, without, with_method):
    data = frozen()
    x, y, depth = data["x"], data["y"], data["depth"]
    movement = without().evaluate(x=x, y=y, depth=depth)
    reference = with_method().evaluate(x=x, y=y, depth=depth)
    for field in FIELDS:
        array, expected = getattr(movement, field), getattr(reference, field)
        assert np.isnan(array[:, :2]).all()
        np.testing.assert_array_equal(array[:, 2], expected[:, 2])
    assert movement.horizontal_given.dtype == bool
    assert not movement.horizontal_given.any()
    np.testing.assert_array_equal(
        movement.horizontal_directions, [[*TUNNEL.normal, 0.0]]
    )
    np.testing.assert_array_equal(movement.verdict, reference.verdict)
    assert movement.flags[:-1] == reference.flags
    flag = movement.flags[-1]
    assert flag.verdict == "within"
    assert flag.reason == NOT_GIVEN
    assert flag.points == tuple(range(x.size))


# unchecked-limits AC 4: with no horizontal movement, the unchecked-range flag
# is still there, beside the not-given flag.


@pytest.mark.parametrize(
    "source",
    [at_surface(None), at_depth(None), at_depth(None, "oteo")],
    ids=["surface", "mair", "oteo"],
)
def test_none_keeps_the_unchecked_range_flag(source):
    movement = source.evaluate(x=[0.0, 5.0], y=[0.0, 0.0], depth=[0.0, 0.0])
    reasons = [flag.reason for flag in movement.flags]
    assert len(reasons) == 2
    assert sum(r.startswith("No validity range is checked for ") for r in reasons) == 1
    assert sum("not given" in r for r in reasons) == 1
