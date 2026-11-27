import math

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pytest
from doubles import assert_drawn_as_with_the_method, not_given_notes
from matplotlib.patches import Rectangle

import garisenda as gs


def line(ax, gid):
    (found,) = [item for item in ax.get_lines() if item.get_gid() == gid]
    return found


# AC 7


def test_returns_a_figure_and_four_axes(case_a):
    fig, axs = gs.plot.profile(case_a)
    assert isinstance(fig, mpl.figure.Figure)
    assert len(axs) == 4
    assert all(ax.figure is fig for ax in axs)


@pytest.mark.parametrize(
    ("panel", "column", "factor"),
    [
        (0, "vertical", 1e3),
        (1, "along", 1e3),
        (1, "lateral", 1e3),
        (2, "along_strain", 1e6),
        (3, "vertical_curvature", 1e3),
        (3, "lateral_curvature", 1e3),
    ],
)
def test_lines_are_the_columns_in_display_units(case_a, panel, column, factor):
    _, axs = gs.plot.profile(case_a)
    drawn = line(axs[panel], column)
    values = case_a.values
    np.testing.assert_allclose(drawn.get_xdata(), values["distance"], rtol=1e-12)
    np.testing.assert_allclose(drawn.get_ydata(), values[column] * factor, rtol=1e-12)


def test_display_units_change_the_lines_and_labels(case_a):
    _, axs = gs.plot.profile(case_a, display_units={"displacement": "m"})
    np.testing.assert_allclose(
        line(axs[0], "vertical").get_ydata(), case_a.values["vertical"], rtol=1e-12
    )
    assert axs[0].get_ylabel() == "Settlement (m)"
    assert axs[2].get_ylabel() == "Strain along (µε)"
    assert axs[3].get_ylabel() == "Curvature (1/km)"
    assert axs[3].get_xlabel() == "Distance along utility (m)"


def test_settlement_axis_points_down(case_a):
    _, axs = gs.plot.profile(case_a)
    assert axs[0].yaxis_inverted()
    assert not axs[2].yaxis_inverted()


def test_governing_values_marked_at_their_distances(case_a):
    _, axs = gs.plot.profile(case_a)
    panels = {"vertical": 0, "along_strain": 2, "vertical_curvature": 3}
    factors = {"vertical": 1e3, "along_strain": 1e6, "vertical_curvature": 1e3}
    for row in case_a.governing().itertuples():
        mark = line(axs[panels[row.column]], f"governing:{row.name}")
        assert mark.get_xdata()[0] == pytest.approx(row.distance, rel=1e-12)
        assert mark.get_ydata()[0] == pytest.approx(
            row.value * factors[row.column], rel=1e-12
        )


def test_critical_stations_ticked(case_a):
    _, axs = gs.plot.profile(case_a)
    values = case_a.values
    expected = values["distance"][values["critical"]]
    for ax in axs:
        np.testing.assert_allclose(line(ax, "critical").get_xdata(), expected)


def test_case_c_shaded_with_the_reason_under_the_figure(case_c):
    _, axs = gs.plot.profile(case_c)
    for ax in axs:
        (shade,) = [
            patch
            for patch in ax.patches
            if isinstance(patch, Rectangle) and patch.get_gid() == "outside"
        ]
        assert shade.get_x() == pytest.approx(0.0)
        assert shade.get_x() + shade.get_width() == pytest.approx(40.0)
    (note,) = [text for text in axs[-1].texts if text.get_gid() == "flags"]
    below, unchecked, first, last = case_c.warnings
    assert note.get_text().splitlines()[:2] == [
        f"Outside (11 stations, 0 to 40 m): {below.reason}",
        f"Within (11 stations, 0 to 40 m): {unchecked.reason}",
    ]
    # The ends are flagged too, but outside is worse, so not shaded marginal.
    assert first.verdict == last.verdict == "marginal"
    assert not [p for ax in axs for p in ax.patches if p.get_gid() == "marginal"]


def test_case_a_shades_its_flagged_ends(case_a):
    # -20 m to 20 m over i = 10 m: sqrt(3) i is 2.679 m inside each end.
    inside = 20 - 10 * math.sqrt(3)
    _, axs = gs.plot.profile(case_a)
    for ax in axs:
        shades = [patch for patch in ax.patches if patch.get_gid()]
        assert {patch.get_gid() for patch in shades} == {"marginal"}
        spans = sorted((p.get_x(), p.get_x() + p.get_width()) for p in shades)
        assert spans == [
            (0.0, pytest.approx(inside)),
            (pytest.approx(40 - inside), pytest.approx(40.0)),
        ]
    (note,) = [text for text in axs[-1].texts if text.get_gid() == "flags"]
    unchecked, first, last = note.get_text().splitlines()
    assert unchecked.startswith(
        "Within (11 stations, 0 to 40 m): No validity range is checked for "
    )
    assert first.startswith("Marginal (2 stations, 0 to 2.679 m): The trough's")
    assert last.startswith("Marginal (2 stations, 37.32 to 40 m): The trough's")


def test_offset_axis_only_for_a_built_utility(case_a, case_d):
    _, axs = gs.plot.profile(case_a)
    assert len(axs[0].child_axes) == 1
    _, axs = gs.plot.profile(case_d)
    assert axs[0].child_axes == []


def twin_profile(reference_offset):
    """North and south twins 15 m apart; the utility built from a parallel tunnel."""
    north = gs.sources.IdealizedTunnel(
        reference_point=(0, 0),
        azimuth=0 * gs.units.degree,
        diameter=6.0,
        axis_depth=20.0,
    )
    south = north.parallel(offset=15.0, diameter=6.0, axis_depth=20.0)
    reference = north.parallel(offset=reference_offset, diameter=6.0, axis_depth=20.0)
    utility = gs.utilities.perpendicular_utility(
        reference,
        utility_id="W-1",
        station=50,
        start_offset=-20,
        end_offset=20,
        depth=0,
        elevation_reference="axis",
        diameter=0.3,
    )
    source = gs.superpose(
        **{
            name: gs.sources.transverse_surface_trough(
                tunnel,
                volume_loss=1 * gs.units.percent,
                trough_width_parameter=0.5,
                horizontal_movement=gs.sources.toward_axis(),
            )
            for name, tunnel in (("north", north), ("south", south))
        }
    )
    return gs.movement_profile(utility, source, spacing=5.0)


def top_label(result):
    _, axs = gs.plot.profile(result)
    (top,) = axs[0].child_axes
    return top.get_xlabel()


def test_offset_axis_names_the_single_tunnel(case_a):
    assert top_label(case_a) == "Offset from tunnel axis (m)"


def test_offset_axis_names_the_twin_the_utility_was_built_from():
    assert top_label(twin_profile(0.0)) == "Offset from axis of tunnel 'north' (m)"
    assert top_label(twin_profile(15.0)) == "Offset from axis of tunnel 'south' (m)"


def test_offset_axis_is_the_reference_when_no_twin_is_on_it():
    assert top_label(twin_profile(7.5)) == "Offset from reference tunnel axis (m)"


def test_draws_into_given_axes(case_a):
    fig, given = plt.subplots(4, 1, sharex=True)
    before = plt.get_fignums()
    returned_fig, returned = gs.plot.profile(case_a, axs=given)
    assert plt.get_fignums() == before
    assert returned_fig is fig
    assert list(returned) == list(given)
    assert line(given[0], "vertical")


def test_wrong_number_of_axes_raises(case_a):
    _, given = plt.subplots(2, 1)
    with pytest.raises(ValueError, match="4 matplotlib Axes"):
        gs.plot.profile(case_a, axs=given)


# AC 9


def test_leaves_no_global_state(case_c):
    before = dict(mpl.rcParams)
    gs.plot.profile(case_c)
    assert dict(mpl.rcParams) == before


# M2 (a), spec decision 13, AC 9: the notes name each flag's source.


def test_flag_notes_name_their_source(twins_below_the_surface):
    twins = twins_below_the_surface
    _, axs = gs.plot.profile(twins)
    (note,) = [text for text in axs[-1].texts if text.get_gid() == "flags"]
    lines = note.get_text().splitlines()
    assert len(lines) == 4
    for text, flag in zip(lines, twins.warnings, strict=True):
        assert text.startswith(f"{flag.verdict.capitalize()} (")
        assert text.endswith(f": {flag.source}: {flag.reason}")


# M3 (a), spec decision 13, AC 15: a check result in six panels

CHECK_LINES = [
    (0, "vertical", 1e3, False),
    (1, "along", 1e3, False),
    (1, "lateral", 1e3, False),
    (2, "axial_strain", 1e6, True),
    (3, "vertical_curvature", 1e3, True),
    (3, "lateral_curvature", 1e3, True),
    (3, "resultant_curvature", 1e3, True),
    (4, "vertical_bending_strain", 1e6, False),
    (4, "lateral_bending_strain", 1e6, False),
    (4, "bending_strain", 1e6, True),
    (5, "tensile_strain", 1e6, True),
    (5, "compressive_strain", 1e6, True),
]


def test_a_check_draws_six_panels(checked):
    fig, axs = gs.plot.profile(checked)
    assert len(axs) == 6
    assert all(ax.figure is fig for ax in axs)
    assert axs[2].get_ylabel() == "Axial strain (µε)"
    assert axs[5].get_ylabel() == "Combined strain (µε)"
    assert "1 m" in fig.get_suptitle()


@pytest.mark.parametrize(("panel", "column", "factor", "discrete"), CHECK_LINES)
def test_a_check_draws_each_column_and_its_discrete_one(
    checked, panel, column, factor, discrete
):
    _, axs = gs.plot.profile(checked)
    values = checked.values
    drawn = line(axs[panel], column)
    np.testing.assert_allclose(drawn.get_ydata(), values[column] * factor, rtol=1e-12)
    gid = f"discrete_{column}"
    dashed = [item for item in axs[panel].get_lines() if item.get_gid() == gid]
    if not discrete:
        assert not dashed
        return
    (dashed,) = dashed
    assert dashed.get_color() == drawn.get_color()
    assert dashed.get_linestyle() != drawn.get_linestyle()
    expected = values[f"discrete_{column}"].to_numpy(dtype=float) * factor
    np.testing.assert_allclose(dashed.get_ydata(), expected, rtol=1e-12)
    # gaps where a station has no discrete value (the ends, spec decision 6)
    assert np.isnan(dashed.get_ydata()[0])


@pytest.mark.parametrize(
    ("panel", "name", "levels"),
    [
        (2, "tensile_strain_limit", [1000.0]),
        (2, "compressive_strain_limit", [-1000.0]),
        (3, "radius_of_curvature_limit", [0.2, -0.2]),  # 1/(5000 m), in 1/km
        (4, "bending_strain_limit", [50.0]),
        (5, "tensile_strain_limit", [1000.0]),
        (5, "compressive_strain_limit", [-1000.0]),
    ],
)
def test_a_check_draws_its_limits(checked, panel, name, levels):
    _, axs = gs.plot.profile(checked)
    drawn = [item for item in axs[panel].get_lines() if item.get_gid() == name]
    assert sorted(item.get_ydata()[0] for item in drawn) == pytest.approx(
        sorted(levels), rel=1e-12
    )
    assert [text for text in axs[panel].texts if text.get_gid() == name]


@pytest.mark.parametrize(
    ("panel", "check", "factor"),
    [
        (2, "axial_tension", 1e6),
        (2, "axial_compression", 1e6),
        (3, "radius_of_curvature", None),
        (4, "bending", 1e6),
        (5, "tensile_strain", 1e6),
        (5, "compressive_strain", 1e6),
    ],
)
def test_a_check_marks_each_governing_value(checked, panel, check, factor):
    _, axs = gs.plot.profile(checked)
    row = checked.checks.set_index("check").loc[check]
    mark = line(axs[panel], f"check:{check}")
    assert mark.get_xdata()[0] == pytest.approx(row["governing_distance"], rel=1e-12)
    expected = 1e3 / row["value"] if factor is None else row["value"] * factor
    assert mark.get_ydata()[0] == pytest.approx(expected, rel=1e-12)
    (text,) = [item for item in axs[panel].texts if item.get_gid() == f"check:{check}"]
    assert f"u = {row['utilization']:.2f}" in text.get_text()


def test_a_check_keeps_the_settlement_marker_only(checked):
    _, axs = gs.plot.profile(checked)
    marks = [
        str(item.get_gid())
        for ax in axs
        for item in ax.get_lines()
        if str(item.get_gid()).startswith("governing:")
    ]
    assert marks == ["governing:largest_settlement"]


@pytest.mark.parametrize(
    ("limit", "panels", "note"),
    [
        ("tensile_strain_limit", (2, 5), "no tensile limit"),
        ("bending_strain_limit", (4,), "no bending limit"),
        ("radius_of_curvature_limit", (3,), "no radius limit"),
    ],
)
def test_a_limit_of_none_draws_no_line(make_check, limit, panels, note):
    result = make_check(**{limit: None})
    _, axs = gs.plot.profile(result)
    for panel in panels:
        ax = axs[panel]
        assert not [item for item in ax.get_lines() if item.get_gid() == limit]
        (text,) = [item for item in ax.texts if item.get_gid() == "no_limit"]
        assert text.get_text() == note
    for index, ax in enumerate(axs):
        if index not in panels:
            assert not [item for item in ax.texts if item.get_gid() == "no_limit"]


def test_a_check_shows_the_ends_flag(checked):
    _, axs = gs.plot.profile(checked)
    (note,) = [text for text in axs[-1].texts if text.get_gid() == "flags"]
    unchecked, ends = note.get_text().splitlines()
    assert unchecked.startswith("Within (83 stations, 0 to 80 m): No validity range")
    assert ends.startswith("Within (2 stations, 0 to 80 m)")


def test_a_check_needs_six_axes(checked):
    _, given = plt.subplots(4, 1)
    with pytest.raises(ValueError, match="6 matplotlib Axes"):
        gs.plot.profile(checked, axs=given)
    _, given = plt.subplots(6, 1, sharex=True)
    _, returned = gs.plot.profile(checked, axs=given)
    assert list(returned) == list(given)


def test_a_check_leaves_no_global_state(checked):
    before = dict(mpl.rcParams)
    gs.plot.profile(checked)
    assert dict(mpl.rcParams) == before


# M3 (b), spec decision 17, AC 15: a jointed-pipe check in eight panels

DEGREES = 180.0 / np.pi

JOINT_LINES = [
    (6, "joint_vertical_rotation", DEGREES),
    (6, "joint_lateral_rotation", DEGREES),
    (6, "joint_rotation", DEGREES),
    (7, "joint_opening", 1e3),
    (7, "joint_outer_opening", 1e3),
]


def test_a_jointed_check_draws_eight_panels(jointed):
    fig, axs = gs.plot.profile(jointed)
    assert len(axs) == 8
    assert all(ax.figure is fig for ax in axs)
    assert axs[6].get_ylabel() == "Joint rotation (deg)"
    assert axs[7].get_ylabel() == "Joint opening (mm)"
    assert axs[7].get_xlabel() == "Distance along utility (m)"
    assert fig.get_suptitle().startswith("Jointed pipe check along A")
    assert "4 m pipe length" in fig.get_suptitle()


@pytest.mark.parametrize(("panel", "column", "factor"), JOINT_LINES)
def test_a_jointed_check_draws_each_joint_column(jointed, panel, column, factor):
    _, axs = gs.plot.profile(jointed)
    drawn = line(axs[panel], column)
    expected = jointed.values[column].to_numpy(dtype=float) * factor
    np.testing.assert_allclose(drawn.get_ydata(), expected, rtol=1e-12)
    # no rotation within L of an end, no opening within L/2 (spec decision 10)
    assert np.isnan(drawn.get_ydata()[0])
    assert not [
        item
        for item in axs[panel].get_lines()
        if item.get_gid() == f"discrete_{column}"
    ]


def test_the_outer_opening_is_dashed(jointed):
    _, axs = gs.plot.profile(jointed)
    axis = line(axs[7], "joint_opening")
    outer = line(axs[7], "joint_outer_opening")
    assert axis.get_linestyle() == "-"
    assert outer.get_linestyle() != "-"


def test_a_jointed_check_keeps_the_barrel_panels(jointed):
    _, axs = gs.plot.profile(jointed)
    drawn = line(axs[3], "discrete_vertical_curvature")
    expected = jointed.values["discrete_vertical_curvature"].to_numpy(dtype=float)
    np.testing.assert_allclose(drawn.get_ydata(), expected * 1e3, rtol=1e-12)


@pytest.mark.parametrize(
    ("panel", "name", "level"),
    [
        (6, "joint_rotation_limit", 1.5),  # degrees, as given
        (7, "joint_pullout_limit", 15.0),  # mm
        (3, "radius_of_curvature_limit", 0.2),  # the barrel's, 1/(5000 m)
    ],
)
def test_a_jointed_check_draws_its_joint_limits(jointed, panel, name, level):
    _, axs = gs.plot.profile(jointed)
    drawn = [item for item in axs[panel].get_lines() if item.get_gid() == name]
    assert max(item.get_ydata()[0] for item in drawn) == pytest.approx(level, rel=1e-9)
    assert [text for text in axs[panel].texts if text.get_gid() == name]


@pytest.mark.parametrize(
    ("panel", "check", "factor"),
    [(6, "joint_rotation", DEGREES), (7, "joint_pullout", 1e3)],
)
def test_a_jointed_check_marks_the_governing_joints(jointed, panel, check, factor):
    _, axs = gs.plot.profile(jointed)
    row = jointed.checks.set_index("check").loc[check]
    mark = line(axs[panel], f"check:{check}")
    assert mark.get_xdata()[0] == pytest.approx(row["governing_distance"], rel=1e-12)
    assert mark.get_ydata()[0] == pytest.approx(row["value"] * factor, rel=1e-12)
    (text,) = [item for item in axs[panel].texts if item.get_gid() == f"check:{check}"]
    assert f"u = {row['utilization']:.2f}" in text.get_text()


def test_the_closure_is_marked(jointed):
    # case J-A: closure -2.71722 mm at 40 m (spec, Hand calculations)
    _, axs = gs.plot.profile(jointed)
    mark = line(axs[7], "closure")
    assert mark.get_xdata()[0] == pytest.approx(40.0, abs=1e-6)
    assert mark.get_ydata()[0] == pytest.approx(-2.71722, rel=2e-5)
    (text,) = [item for item in axs[7].texts if item.get_gid() == "closure"]
    assert "not checked" in text.get_text()
    assert not [
        item for ax in axs[:7] for item in ax.get_lines() if item.get_gid() == "closure"
    ]


def test_a_joint_limit_of_none_draws_no_line(make_jointed):
    result = make_jointed(joint_rotation_limit=None, joint_pullout_limit=None)
    _, axs = gs.plot.profile(result)
    for panel, limit, note in [
        (6, "joint_rotation_limit", "no rotation limit"),
        (7, "joint_pullout_limit", "no pullout limit"),
    ]:
        assert not [i for i in axs[panel].get_lines() if i.get_gid() == limit]
        (text,) = [i for i in axs[panel].texts if i.get_gid() == "no_limit"]
        assert text.get_text() == note


def test_the_rotation_axis_follows_display_units(jointed):
    _, axs = gs.plot.profile(jointed, display_units={"angle": "radian"})
    assert axs[6].get_ylabel() == "Joint rotation (rad)"
    np.testing.assert_allclose(
        line(axs[6], "joint_rotation").get_ydata(),
        jointed.values["joint_rotation"],
        rtol=1e-12,
    )


def test_a_jointed_check_needs_eight_axes(jointed):
    _, given = plt.subplots(6, 1)
    with pytest.raises(ValueError, match="8 matplotlib Axes"):
        gs.plot.profile(jointed, axs=given)
    _, given = plt.subplots(8, 1, sharex=True)
    _, returned = gs.plot.profile(jointed, axs=given)
    assert list(returned) == list(given)


def test_a_jointed_check_leaves_no_global_state(jointed):
    before = dict(mpl.rcParams)
    gs.plot.profile(jointed)
    assert dict(mpl.rcParams) == before


# horizontal-movement spec, AC 14: a panel whose quantity isn't given draws no
# line and says so; every other panel draws as with the method.


@pytest.fixture
def without_horizontal(make_check, make_jointed):
    figures = {}
    for name, check in (("continuous", make_check), ("jointed", make_jointed)):
        figures[name] = (
            gs.plot.profile(check(horizontal_movement=None))[1],
            gs.plot.profile(check())[1],
        )
    yield figures
    plt.close("all")


MISSING_PIPE = {
    (1, "along"),
    (2, "axial_strain"),
    (2, "discrete_axial_strain"),
    (5, "tensile_strain"),
    (5, "discrete_tensile_strain"),
    (5, "compressive_strain"),
    (5, "discrete_compressive_strain"),
    (2, "check:axial_tension"),
    (2, "check:axial_compression"),
    (5, "check:tensile_strain"),
    (5, "check:compressive_strain"),
}


@pytest.mark.parametrize("kind", ["continuous", "jointed"])
def test_pipe_panels_without_horizontal_movement(without_horizontal, kind):
    without, method = without_horizontal[kind]
    missing = set(MISSING_PIPE)
    if kind == "jointed":
        missing |= {
            (7, "joint_opening"),
            (7, "joint_outer_opening"),
            (7, "check:joint_pullout"),
            (7, "closure"),
        }
    assert_drawn_as_with_the_method(without, method, missing)
    notes = [not_given_notes(ax) for ax in without]
    assert notes[1] == {
        "not_given:horizontal_movement": (
            "Along not given: the source's horizontal movement"
        )
    }
    for panel, name in ((2, "axial_strain"), (5, "combined_strain")):
        assert notes[panel] == {
            f"not_given:{name}": "Not determined: horizontal movement not given"
        }
    if kind == "jointed":
        assert notes[7] == {
            "not_given:joint_opening": "Not determined: horizontal movement not given"
        }
    noted = {1, 2, 5, 7}
    assert all(not notes[panel] for panel in range(len(notes)) if panel not in noted)
    # The method's figure has no such note.
    assert not any(not_given_notes(ax) for ax in method)


@pytest.mark.parametrize("kind", ["continuous", "jointed"])
def test_a_lone_zero_line_is_named_and_readable(without_horizontal, kind):
    # Square to the tunnel, the lateral movement is exactly zero and is the
    # horizontal panel's only line: it keeps its legend, and its axis isn't
    # scaled to rounding noise.
    without, _ = without_horizontal[kind]
    ax = without[1]
    assert [text.get_text() for text in ax.get_legend().get_texts()] == ["Lateral"]
    low, high = sorted(ax.get_ylim())
    assert low == pytest.approx(-0.055) and high == pytest.approx(0.055)


def test_a_superposition_names_the_source_without_it(case_a):
    tunnel_ = case_a.source.tunnel
    twin = tunnel_.parallel(offset=15.0, diameter=6.0, axis_depth=20.0)

    def trough(reference, horizontal_movement):
        return gs.sources.transverse_surface_trough(
            reference,
            volume_loss=1 * gs.units.percent,
            trough_width_parameter=0.5,
            horizontal_movement=horizontal_movement,
        )

    source = gs.superpose(
        north=trough(tunnel_, gs.sources.toward_axis()), south=trough(twin, None)
    )
    result = gs.movement_profile(case_a.asset, source, spacing=5.0)
    fig, axs = gs.plot.profile(result)
    assert not_given_notes(axs[1]) == {
        "not_given:horizontal_movement": (
            "Along not given: horizontal movement of 'south'"
        )
    }
    assert not_given_notes(axs[2]) == {
        "not_given:strain_along": "Not determined: horizontal movement not given"
    }
    plt.close(fig)


def test_without_horizontal_movement_leaves_no_global_state(make_check):
    before = dict(mpl.rcParams)
    fig, _ = gs.plot.profile(make_check(horizontal_movement=None))
    plt.close(fig)
    assert dict(mpl.rcParams) == before
