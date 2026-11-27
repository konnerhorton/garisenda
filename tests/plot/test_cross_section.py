import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pytest
from doubles import (
    assert_drawn_as_with_the_method,
    linear_width_double,
    not_given_notes,
)
from matplotlib.patches import Circle, Rectangle

import garisenda as gs


def line(ax, gid):
    (found,) = [item for item in ax.get_lines() if item.get_gid() == gid]
    return found


def patch(ax, gid, kind):
    (found,) = [
        item for item in ax.patches if isinstance(item, kind) and item.get_gid() == gid
    ]
    return found


# AC 8


def test_returns_a_figure_and_three_axes(case_a):
    fig, axs = gs.plot.cross_section(case_a)
    assert isinstance(fig, mpl.figure.Figure)
    assert len(axs) == 3


def test_trough_matches_the_source_at_the_surface(case_a):
    _, (top, middle, _) = gs.plot.cross_section(case_a)
    trough = line(top, "vertical")
    offset = np.asarray(trough.get_xdata())
    assert len(offset) == 401
    # The wider of the utility's offsets (20 m) and 3i (30 m).
    assert offset[0] == pytest.approx(-30.0)
    assert offset[-1] == pytest.approx(30.0)
    source = case_a.source
    sampled = [0, 100, 200, 333, 400]
    # The tunnel runs along +y through (0, 0), so offset is x and station is y.
    movement = source.evaluate(
        x=offset[sampled], y=np.full(len(sampled), 50.0), depth=np.zeros(5)
    )
    np.testing.assert_allclose(
        np.asarray(trough.get_ydata())[sampled],
        movement.displacement[:, 2] * 1e3,
        rtol=1e-12,
    )
    horizontal = np.asarray(line(middle, "horizontal").get_ydata())
    # Offset is x here, so u_n (positive right) is u_x.
    expected = movement.displacement[:, 0] * 1e3
    np.testing.assert_allclose(horizontal[sampled], expected, rtol=1e-12, atol=1e-15)
    assert horizontal[200] == 0.0
    # The trough draws the ground toward its axis: left on the right, and back.
    assert np.all(horizontal[201:] < 0)
    assert np.all(horizontal[:200] > 0)


def test_utility_stations_marked_from_values(case_a):
    _, (top, middle, _) = gs.plot.cross_section(case_a)
    values = case_a.values
    stations = line(top, "stations:vertical")
    np.testing.assert_allclose(stations.get_xdata(), values["offset"], rtol=1e-12)
    np.testing.assert_allclose(
        stations.get_ydata(), values["vertical"] * 1e3, rtol=1e-12
    )
    horizontal = line(middle, "stations:horizontal")
    # Case A runs from offset -20 to 20, so along is positive right.
    np.testing.assert_allclose(
        horizontal.get_ydata(), values["along"] * 1e3, rtol=1e-12, atol=1e-15
    )


def test_inflection_points_marked(case_a):
    _, axs = gs.plot.cross_section(case_a)
    for ax in axs[:2]:
        marks = [item for item in ax.get_lines() if item.get_gid() == "inflection"]
        assert sorted(item.get_xdata()[0] for item in marks) == [-10.0, 10.0]


def test_only_settlement_points_down(case_a):
    _, axs = gs.plot.cross_section(case_a)
    assert [ax.yaxis_inverted() for ax in axs] == [True, False, True]


def test_tunnel_and_utility_in_the_section(case_a, case_c):
    _, (_, _, bottom) = gs.plot.cross_section(case_a)
    bore = patch(bottom, "tunnel", Circle)
    assert bore.center == (0.0, 20.0)
    assert bore.radius == 3.0
    assert bottom.yaxis_inverted()
    assert bottom.get_aspect() == 1.0
    _, (_, _, bottom) = gs.plot.cross_section(case_c)
    band = patch(bottom, "utility", Rectangle)
    # Case C: bottom at elevation 97.0, ground 100.0, diameter 0.6: axis 2.7 m.
    assert band.get_x() == pytest.approx(-20.0)
    assert band.get_width() == pytest.approx(40.0)
    assert band.get_y() == pytest.approx(2.7 - 0.3)
    assert band.get_height() == pytest.approx(0.6)


def test_case_c_stations_ringed_with_the_reason(case_c):
    _, (top, middle, bottom) = gs.plot.cross_section(case_c)
    for ax in (top, middle):
        ringed = line(ax, "outside")
        np.testing.assert_allclose(ringed.get_xdata(), case_c.values["offset"])
    (note,) = [text for text in bottom.texts if text.get_gid() == "flags"]
    assert case_c.warnings[0].reason in note.get_text()


def test_display_units(case_a):
    _, (top, middle, bottom) = gs.plot.cross_section(
        case_a, display_units={"displacement": "m", "length": "ft"}
    )
    assert top.get_ylabel() == "Settlement at the surface (m)"
    assert middle.get_ylabel() == "Horizontal at the surface (m)"
    assert bottom.get_xlabel() == "Offset from tunnel axis (ft)"
    assert patch(bottom, "tunnel", Circle).radius == pytest.approx(3.0 / 0.3048)


def test_a_direct_utility_raises_naming_the_plan_figure(case_d):
    with pytest.raises(ValueError, match="plan figure"):
        gs.plot.cross_section(case_d)


def test_draws_into_given_axes(case_a):
    fig, given = plt.subplots(3, 1, sharex=True)
    before = plt.get_fignums()
    returned_fig, _ = gs.plot.cross_section(case_a, axs=given)
    assert plt.get_fignums() == before
    assert returned_fig is fig


# AC 9


def test_leaves_no_global_state(case_c):
    before = dict(mpl.rcParams)
    gs.plot.cross_section(case_c)
    assert dict(mpl.rcParams) == before


# M2 (a), spec decision 14, AC 14: several tunnels.

u = gs.units


TOWARD_AXIS = object()
"""Toward the axis, the troughs' horizontal movement unless a test gives another."""


def north_tunnel():
    return gs.sources.IdealizedTunnel(
        reference_point=(0, 0), azimuth=0 * u.degree, diameter=6.0, axis_depth=20.0
    )


def trough_of(tunnel, horizontal_movement=TOWARD_AXIS):
    if horizontal_movement is TOWARD_AXIS:
        horizontal_movement = gs.sources.toward_axis()
    return gs.sources.transverse_surface_trough(
        tunnel,
        volume_loss=1 * u.percent,
        trough_width_parameter=0.5,
        horizontal_movement=horizontal_movement,
    )


def over(north, source):
    utility = gs.utilities.perpendicular_utility(
        north,
        utility_id="W-1",
        station=50,
        start_offset=-20,
        end_offset=20,
        depth=0,
        elevation_reference="axis",
        diameter=0.3,
    )
    return gs.movement_profile(utility, source, spacing=5.0)


@pytest.fixture
def twins_a():
    """Case A: equal twins 15 m apart."""
    north = north_tunnel()
    south = north.parallel(offset=15.0, diameter=6.0, axis_depth=20.0)
    return over(north, gs.superpose(north=trough_of(north), south=trough_of(south)))


@pytest.fixture
def crossing():
    """North, and east crossing it at 90 degrees, 30 m up-station of the section."""
    north = north_tunnel()
    east = gs.sources.IdealizedTunnel(
        reference_point=(0, 80), azimuth=90 * u.degree, diameter=6.0, axis_depth=26.0
    )
    return over(north, gs.superpose(north=trough_of(north), east=trough_of(east)))


def gids(ax):
    return {item.get_gid() for item in [*ax.get_lines(), *ax.patches, *ax.texts]}


def test_twins_draw_both_bores_axes_and_troughs(twins_a):
    _, (top, middle, bottom) = gs.plot.cross_section(twins_a)
    north = patch(bottom, "tunnel:north", Circle)
    south = patch(bottom, "tunnel:south", Circle)
    assert north.center == (0.0, 20.0)
    assert south.center == pytest.approx((15.0, 20.0))
    assert {"axis_depth:north", "cover:north", "axis_depth:south", "cover:south"} <= {
        text.get_gid() for text in bottom.texts
    }
    for ax in (top, middle, bottom):
        assert line(ax, "axis:north").get_xdata()[0] == 0.0
        assert line(ax, "axis:south").get_xdata()[0] == pytest.approx(15.0)
        assert "inflection" not in gids(ax)
    for ax, key in ((top, "vertical"), (middle, "horizontal")):
        assert line(ax, key).get_label() == "Combined"
        # Each tunnel's own trough is dashed differently, so the legend
        # tells them apart.
        north, south = (line(ax, f"trough:{name}:{key}") for name in ("north", "south"))
        assert north.get_linestyle() == "--"
        assert south.get_linestyle() == ":"
    assert bottom.get_xlabel() == "Offset from axis of tunnel 'north' (m)"
    assert "note" not in gids(bottom)


def test_twins_combined_trough_is_case_a(twins_a):
    _, (top, middle, _) = gs.plot.cross_section(twins_a)
    combined = line(top, "vertical")
    offset = np.asarray(combined.get_xdata())
    # The utility's offsets (-20 to 20) and each axis +-3i: -30 to 45.
    assert offset[0] == pytest.approx(-30.0)
    assert offset[-1] == pytest.approx(45.0)
    assert offset[200] == pytest.approx(7.5)
    # Case A at o = 7.5: S = 2 S_max exp(-7.5^2 / 200), in mm.
    assert combined.get_ydata()[200] == pytest.approx(1.7028921e-2 * 1e3, rel=1e-6)
    parts = sum(
        np.asarray(line(top, f"trough:{name}:vertical").get_ydata())
        for name in ("north", "south")
    )
    np.testing.assert_allclose(combined.get_ydata(), parts, rtol=1e-12)
    horizontal = np.asarray(line(middle, "horizontal").get_ydata())
    assert horizontal[200] == pytest.approx(0.0, abs=1e-12)


def test_a_crossing_tunnel_isnt_drawn_and_is_noted(crossing):
    _, (top, middle, bottom) = gs.plot.cross_section(crossing)
    assert patch(bottom, "tunnel:north", Circle).center == (0.0, 20.0)
    assert not [p for p in bottom.patches if p.get_gid() == "tunnel:east"]
    assert "axis:east" not in gids(top)
    (note,) = [text for text in bottom.texts if text.get_gid() == "note"]
    assert note.get_text().startswith("east isn't parallel to the reference tunnel")
    assert note.get_text().endswith("the troughs include it.")
    for ax, key in ((top, "vertical"), (middle, "horizontal")):
        line(ax, f"trough:east:{key}")


def test_a_lone_trough_has_no_names_or_note(case_a):
    _, (top, middle, bottom) = gs.plot.cross_section(case_a)
    assert line(top, "vertical").get_label() == "Trough"
    for ax in (top, middle, bottom):
        assert not {gid for gid in gids(ax) if gid and ":" in gid} - {
            "stations:vertical",
            "stations:horizontal",
        }
    assert "note" not in gids(bottom)


def test_twin_flags_are_named_under_the_section(twins_below_the_surface):
    _, (_, _, bottom) = gs.plot.cross_section(twins_below_the_surface)
    (note,) = [text for text in bottom.texts if text.get_gid() == "flags"]
    for flag in twins_below_the_surface.warnings:
        assert f": {flag.source}: {flag.reason}" in note.get_text()


def test_several_tunnels_leave_no_global_state(crossing):
    before = dict(mpl.rcParams)
    gs.plot.cross_section(crossing)
    assert dict(mpl.rcParams) == before


# M2 (b), spec decision 9, AC 10: the trough at the utility's depth.


def mair(*, depth, start_offset=-20, end_offset=20):
    """M1's tunnel with Mair's trough, a utility at a depth across it."""
    tunnel = north_tunnel()
    source = gs.sources.transverse_trough(
        tunnel,
        volume_loss=1 * u.percent,
        trough_width=gs.sources.mair_trough_width(),
        horizontal_movement=gs.sources.constant_volume(),
    )
    utility = gs.utilities.perpendicular_utility(
        tunnel,
        utility_id="W-1",
        station=50,
        start_offset=start_offset,
        end_offset=end_offset,
        depth=depth,
        elevation_reference="axis",
        diameter=0.3,
    )
    return gs.movement_profile(utility, source, spacing=5.0)


def test_mair_trough_drawn_at_the_utility_depth():
    _, (top, middle, _) = gs.plot.cross_section(mair(depth=10.0))
    trough = line(top, "vertical")
    offset = np.asarray(trough.get_xdata())
    assert offset[200] == pytest.approx(0.0, abs=1e-12)
    # Case A, z = 10 m, o = 0: S = 1.67108552e-2 m.
    assert trough.get_ydata()[200] == pytest.approx(16.7108552, rel=1e-6)
    assert top.get_ylabel() == "Settlement at depth 10 m (mm)"
    assert middle.get_ylabel() == "Horizontal at depth 10 m (mm)"
    for ax in (top, middle):
        marks = [item for item in ax.get_lines() if item.get_gid() == "inflection"]
        assert sorted(item.get_xdata()[0] for item in marks) == pytest.approx(
            [-6.75, 6.75]
        )


def test_a_surface_trough_is_still_drawn_at_the_surface(case_c):
    _, (top, _, _) = gs.plot.cross_section(case_c)
    assert top.get_ylabel() == "Settlement at the surface (mm)"


def test_a_utility_beside_the_bore_draws_with_a_break():
    result = mair(depth=18.0, start_offset=5, end_offset=20)
    _, (top, middle, _) = gs.plot.cross_section(result)
    for ax, key in ((top, "vertical"), (middle, "horizontal")):
        trough = line(ax, key)
        offset = np.asarray(trough.get_xdata())
        drawn = np.asarray(trough.get_ydata())
        # Inside the bore at 18 m: |o| < sqrt(3^2 - 2^2).
        inside = np.abs(offset) < np.sqrt(5.0)
        assert inside.any()
        assert np.isnan(drawn[inside]).all()
        assert np.isfinite(drawn[~inside]).all()
    assert not result.values.isna().any().any()
    # Below the crown, i is the crown's: 4.475 m.
    marks = [item for item in top.get_lines() if item.get_gid() == "inflection"]
    assert sorted(item.get_xdata()[0] for item in marks) == pytest.approx(
        [-4.475, 4.475]
    )
    assert top.get_ylabel() == "Settlement at depth 18 m (mm)"


def test_a_trough_at_depth_leaves_no_global_state():
    before = dict(mpl.rcParams)
    gs.plot.cross_section(mair(depth=18.0, start_offset=5, end_offset=20))
    assert dict(mpl.rcParams) == before


# M4 (a): a building drawn as its wall at foundation level


def building_profile():
    tunnel = gs.sources.IdealizedTunnel(
        reference_point=(0, 0),
        azimuth=0 * gs.units.degree,
        diameter=6.0,
        axis_depth=20.0,
    )
    source = gs.sources.transverse_trough(
        tunnel,
        volume_loss=1 * gs.units.percent,
        trough_width=linear_width_double(0.5),
        horizontal_movement=gs.sources.constant_volume(),
    )
    wall = gs.buildings.perpendicular_building(
        tunnel,
        building_id="B-1",
        station=50,
        start_offset=-30,
        end_offset=30,
        height=8,
        foundation_depth=2.0,
    )
    return gs.movement_profile(wall, source, spacing=2.5)


def drawn_with(ax, gid):
    return [
        item
        for item in [*ax.get_lines(), *ax.patches, *ax.texts]
        if item.get_gid() == gid
    ]


def test_a_buildings_movement_profile_draws_the_wall_with_no_zones():
    before = dict(mpl.rcParams)
    _, (top, _, bottom) = gs.plot.cross_section(building_profile())
    wall = patch(bottom, "building", Rectangle)
    assert wall.get_x() == pytest.approx(-30.0)
    assert wall.get_width() == pytest.approx(60.0)
    assert wall.get_y() == pytest.approx(2.0 - 8.0)
    assert wall.get_height() == pytest.approx(8.0)
    assert not [item for item in bottom.patches if item.get_gid() == "utility"]
    assert any("B-1, H = 8 m" in text.get_text() for text in bottom.texts)
    assert top.get_ylabel() == "Settlement (mm)\nat foundation level (depth 2 m)"
    for gid in ("zone_end", "zone_label:1", "cutoff"):
        assert not drawn_with(bottom, gid)
    assert dict(mpl.rcParams) == before


# M4 (b), AC 8: a building check's wall, zones and cut-off


@pytest.fixture(scope="module")
def building_section(building_check):
    fig, axs = gs.plot.cross_section(building_check)
    yield axs
    plt.close(fig)


def offset_at(result, where):
    values = result.values
    found = np.flatnonzero(np.isclose(values["distance"], where, rtol=0, atol=1e-9))
    return float(values["offset"].iloc[found[0]])


def test_the_wall_spans_its_offsets_from_foundation_to_its_top(building_section):
    section = building_section[2]
    wall = patch(section, "building", Rectangle)
    assert wall.get_x() == pytest.approx(-30.0)
    assert wall.get_x() + wall.get_width() == pytest.approx(30.0)
    # Depth points down: the wall runs from 1.5 m down to 7.5 m above ground.
    assert wall.get_y() == pytest.approx(-7.5)
    assert wall.get_y() + wall.get_height() == pytest.approx(1.5)
    assert min(section.get_ylim()) <= -7.5


def test_zone_ends_ticked_at_their_rows_offsets(building_check, building_section):
    section = building_section[2]
    ends = building_check.zones["end"].iloc[:-1]
    found = drawn_with(section, "zone_end")
    ticks = sorted(float(item.get_xdata()[0]) for item in found)
    np.testing.assert_allclose(
        ticks, sorted(offset_at(building_check, end) for end in ends), atol=1e-9
    )
    for zone in building_check.zones.itertuples():
        (label,) = drawn_with(section, f"zone_label:{zone.zone}")
        assert label.get_text() == f"{zone.zone} {zone.mode}"


def test_the_cutoff_on_all_three_panels(building_check, building_section):
    zones = building_check.zones
    expected = sorted(
        offset_at(building_check, where)
        for where in (zones["start"].iloc[0], zones["end"].iloc[-1])
    )
    for ax in building_section:
        drawn = sorted(float(item.get_xdata()[0]) for item in drawn_with(ax, "cutoff"))
        np.testing.assert_allclose(drawn, expected, atol=1e-9)


def test_the_trough_is_at_foundation_level(building_section):
    for ax in building_section[:2]:
        assert "at foundation level (depth 1.5 m)" in ax.get_ylabel()


def test_a_building_check_leaves_rcparams(building_check):
    before = dict(mpl.rcParams)
    fig, _ = gs.plot.cross_section(building_check)
    assert dict(mpl.rcParams) == before
    plt.close(fig)


def test_a_building_profile_draws_the_ground_panels():
    _, axs = gs.plot.profile(building_profile())
    assert len(axs) == 4


# Loganathan & Poulos, spec decision 11, criterion 14's figure: drawn at the
# utility's depth to 3 i_w either side, with no inflection marks.

LOGANATHAN_POULOS_WIDTH = 10.195534  # Eq. 9: 3 * 1.15 * (20/6)^0.9, in m.


def loganathan_poulos(*, depth, start_offset=-20, end_offset=20):
    """M1's tunnel with Loganathan & Poulos's field, a utility across it."""
    tunnel = north_tunnel()
    source = gs.sources.loganathan_poulos(
        tunnel,
        equivalent_ground_loss=1 * u.percent,
        poisson_ratio=0.5,
        limit_angle=45 * u.degree,
    )
    utility = gs.utilities.perpendicular_utility(
        tunnel,
        utility_id="W-1",
        station=50,
        start_offset=start_offset,
        end_offset=end_offset,
        depth=depth,
        elevation_reference="axis",
        diameter=0.3,
    )
    return gs.movement_profile(utility, source, spacing=5.0)


def test_loganathan_poulos_drawn_at_depth_to_three_widths_with_no_marks():
    _, (top, middle, section) = gs.plot.cross_section(loganathan_poulos(depth=10.0))
    assert top.get_ylabel() == "Settlement at depth 10 m (mm)"
    assert middle.get_ylabel() == "Horizontal at depth 10 m (mm)"
    for ax, key in ((top, "vertical"), (middle, "horizontal")):
        assert "inflection" not in gids(ax)
        offset = np.asarray(line(ax, key).get_xdata())
        reach = 3 * LOGANATHAN_POULOS_WIDTH
        assert offset[0] == pytest.approx(-reach, abs=3 * 5e-7 + 1e-9)
        assert offset[-1] == pytest.approx(reach, abs=3 * 5e-7 + 1e-9)
    # Criterion 1 at z = 10 m: S(0) = 0.011781816 m; (S, u_n)(5) =
    # (0.0094293153, -0.0027243009) m, in mm on the panels.
    trough = line(top, "vertical")
    assert trough.get_xdata()[200] == pytest.approx(0.0, abs=1e-12)
    assert trough.get_ydata()[200] == pytest.approx(11.781816, abs=5e-7 + 1e-8)
    stations = line(top, "stations:vertical")
    at_five = np.isclose(stations.get_xdata(), 5.0, rtol=0, atol=1e-9)
    assert stations.get_ydata()[at_five] == pytest.approx([9.4293153], abs=5e-8 + 1e-8)
    across = line(middle, "stations:horizontal")
    at_five = np.isclose(across.get_xdata(), 5.0, rtol=0, atol=1e-9)
    assert across.get_ydata()[at_five] == pytest.approx([-2.7243009], abs=5e-8 + 1e-8)
    assert "inflection" not in gids(section)


def test_loganathan_poulos_beside_the_bore_draws_with_a_break():
    result = loganathan_poulos(depth=20.0, start_offset=5, end_offset=20)
    _, (top, middle, _) = gs.plot.cross_section(result)
    for ax, key in ((top, "vertical"), (middle, "horizontal")):
        assert "inflection" not in gids(ax)
        trough = line(ax, key)
        offset = np.asarray(trough.get_xdata())
        drawn = np.asarray(trough.get_ydata())
        inside = np.abs(offset) < 3.0
        assert inside.any()
        assert np.isnan(drawn[inside]).all()
        assert np.isfinite(drawn[~inside]).all()
        assert offset[-1] == pytest.approx(
            3 * LOGANATHAN_POULOS_WIDTH, abs=3 * 5e-7 + 1e-9
        )
    assert top.get_ylabel() == "Settlement at depth 20 m (mm)"
    # Criterion 1 at (5, 20): S = 0.0020500243 m.
    stations = line(top, "stations:vertical")
    at_five = np.isclose(stations.get_xdata(), 5.0, rtol=0, atol=1e-9)
    assert stations.get_ydata()[at_five] == pytest.approx([2.0500243], abs=5e-8 + 1e-8)


def test_loganathan_poulos_leaves_no_global_state():
    before = dict(mpl.rcParams)
    gs.plot.cross_section(loganathan_poulos(depth=20.0, start_offset=5, end_offset=20))
    assert dict(mpl.rcParams) == before


# horizontal-movement spec, AC 14: without horizontal movement the horizontal
# panel draws no combined trough and says so; each source's own trough is drawn
# where that source gives it; every other panel draws as with the method.


def test_a_lone_trough_without_horizontal_movement():
    north = north_tunnel()
    fig, axs = gs.plot.cross_section(over(north, trough_of(north, None)))
    other, expected = gs.plot.cross_section(over(north, trough_of(north)))
    # The utility, -20 m to 20 m over i = 10 m, is end-flagged: its marginal
    # stations are ringed on the curves that are given.
    missing = {(1, "horizontal"), (1, "stations:horizontal"), (1, "marginal")}
    assert_drawn_as_with_the_method(axs, expected, missing)
    assert not_given_notes(axs[1]) == {
        "not_given:horizontal": "Not given: the source's horizontal movement"
    }
    assert not_given_notes(axs[0]) == {}
    assert axs[1].get_legend() is None
    plt.close(fig)
    plt.close(other)


def test_twins_one_without_horizontal_movement():
    north = north_tunnel()
    south = north.parallel(offset=15.0, diameter=6.0, axis_depth=20.0)
    without = over(
        north, gs.superpose(north=trough_of(north), south=trough_of(south, None))
    )
    method = over(north, gs.superpose(north=trough_of(north), south=trough_of(south)))
    fig, axs = gs.plot.cross_section(without)
    other, expected = gs.plot.cross_section(method)
    missing = {
        (1, "horizontal"),
        (1, "stations:horizontal"),
        (1, "trough:south:horizontal"),
        (1, "marginal"),
    }
    assert_drawn_as_with_the_method(axs, expected, missing)
    # North's own trough is its own value, not a partial sum: still drawn.
    assert "trough:north:horizontal" in gids(axs[1])
    assert not_given_notes(axs[1]) == {
        "not_given:horizontal": (
            "Not given: combined trough; horizontal movement of 'south'"
        )
    }
    plt.close(fig)
    plt.close(other)


def test_without_horizontal_movement_leaves_no_global_state():
    north = north_tunnel()
    before = dict(mpl.rcParams)
    fig, _ = gs.plot.cross_section(over(north, trough_of(north, None)))
    plt.close(fig)
    assert dict(mpl.rcParams) == before
