"""A utility that ends short of the trough's peaks: the unchecked-limits spec, AC 6-16.

Hand values (the spec's): the surface trough's critical offsets are 0, +-i,
+-sqrt(3) i, and on an oblique utility also +-sqrt(3 -+ sqrt(6)) i. An end is
flagged when one lies beyond it or less than 3 m inside it, and the reason
says to extend it by (distance past the end) + 3 m.
"""

import math
import re

import numpy as np
import pytest
from doubles import (
    end_flags,
    golden_tunnel,
    surface_trough_with_width,
    twin_troughs,
    utility_across,
)

import garisenda as gs
from garisenda.profile._ends import search_ends

u = gs.units
ROOT3 = math.sqrt(3)
LATERAL = math.sqrt(3 + math.sqrt(6))
PRINTED = 0.0005 + 1e-9  # reasons print 3 decimals: half a unit in the last


def profile(utility, source, spacing=1.0):
    return gs.movement_profile(utility, source, spacing=spacing)


def read(flag):
    """(where, distance, extend) from an end flag's reason."""
    found = re.search(
        r"peak or change sign ([\d.]+) m (beyond|inside) the utility's (first|last) "
        r"vertex",
        flag.reason,
    )
    extend = re.search(r"by at least ([\d.]+) m", flag.reason)
    assert found and extend, flag.reason
    return found.group(3), found.group(2), float(found.group(1)), float(extend.group(1))


def ends(result):
    return {read(flag)[0]: flag for flag in end_flags(result.warnings)}


def near_end_rows(result, end):
    distance = result.values["distance"].to_numpy()
    length = distance[-1]
    rows = distance <= 3.0 if end == "first" else distance >= length - 3.0
    return tuple(np.flatnonzero(rows).tolist())


def assert_flag(result, end, where, distance, extend):
    flag = ends(result)[end]
    assert flag.verdict == "marginal"
    _, found_where, found_distance, found_extend = read(flag)
    assert found_where == where
    assert found_distance == pytest.approx(distance, rel=0, abs=PRINTED)
    assert found_extend == pytest.approx(extend, rel=0, abs=PRINTED)
    assert flag.points == near_end_rows(result, end)
    assert flag.limit == (
        "every peak or sign change of the trough at least 3 m inside the "
        "utility's ends (3 m is provisional)"
    )


# AC 6: too short.


def test_too_short_is_flagged_at_both_ends():
    result = profile(utility_across(-3.0, 3.0), surface_trough_with_width(9))
    assert result.validity == "marginal"
    assert set(ends(result)) == {"first", "last"}
    for end in ("first", "last"):
        assert_flag(result, end, "beyond", 9 * ROOT3 - 3, 9 * ROOT3)
    assert "where nothing is checked" in ends(result)["first"].reason
    assert "Extend it past its first vertex by at least 15.588 m" in (
        ends(result)["first"].reason
    )


def test_too_short_search_finds_the_outermost_critical_points():
    search = search_ends(utility_across(-3.0, 3.0), surface_trough_with_width(9))
    # Offsets -sqrt(3) i and +sqrt(3) i, as distances from the first vertex.
    assert np.isclose(search.critical.min(), 3 - 9 * ROOT3, rtol=0, atol=1e-6)
    assert np.isclose(search.critical.max(), 3 + 9 * ROOT3, rtol=0, atol=1e-6)
    # Extended to 3 i of the axis each way.
    assert np.isclose(search.before, 27 - 3, rtol=0, atol=1e-6)
    assert np.isclose(search.after, 27 - 3, rtol=0, atol=1e-6)


# AC 7: long enough.


def test_long_enough_has_no_end_flag():
    result = profile(utility_across(-25.0, 30.0), surface_trough_with_width(10))
    assert ends(result) == {}
    assert result.validity == "within"
    search = search_ends(utility_across(-25.0, 30.0), surface_trough_with_width(10))
    inside_first = search.critical[search.critical >= 0].min()
    assert np.isclose(inside_first, 25 - 10 * ROOT3, rtol=0, atol=1e-6)  # 7.679


# AC 8: within the margin; and the verdict column at the flags' points.


def test_within_the_margin_is_flagged():
    result = profile(utility_across(-20.0, 20.0), surface_trough_with_width(10))
    for end in ("first", "last"):
        assert_flag(result, end, "inside", 20 - 10 * ROOT3, 3 - (20 - 10 * ROOT3))
    assert "closer than 3 m" in ends(result)["last"].reason
    assert "Extend it past its last vertex by at least 0.321 m" in (
        ends(result)["last"].reason
    )


def test_the_verdict_column_agrees_with_the_flags():
    result = profile(utility_across(-20.0, 20.0), surface_trough_with_width(10))
    verdict = result.values["verdict"].to_numpy()
    flagged = set(near_end_rows(result, "first")) | set(near_end_rows(result, "last"))
    for row, value in enumerate(verdict):
        assert value == ("marginal" if row in flagged else "within"), row


# AC 9: oblique.


def test_oblique_is_flagged_by_the_lateral_curvature_peak():
    utility = utility_across(-25.0, 25.0, angle=45.0)
    result = profile(utility, surface_trough_with_width(10))
    inside = (25 - LATERAL * 10) * math.sqrt(2)  # 2.342 m along the utility
    for end in ("first", "last"):
        assert_flag(result, end, "inside", inside, 3 - inside)
    search = search_ends(utility, surface_trough_with_width(10))
    length = 50 * math.sqrt(2)
    in_utility = search.critical[(search.critical >= 0) & (search.critical <= length)]
    assert np.isclose(in_utility.min(), inside, rtol=0, atol=1e-6)
    assert np.isclose(in_utility.max(), length - inside, rtol=0, atol=1e-6)


def test_the_same_offsets_square_to_the_tunnel_are_not_flagged():
    result = profile(utility_across(-25.0, 25.0), surface_trough_with_width(10))
    assert ends(result) == {}


# AC 10: twin tunnels.


def test_twins_flag_the_last_vertex_only():
    result = profile(utility_across(-80.0, 0.0), twin_troughs())
    assert set(ends(result)) == {"last"}
    outermost = 50 + 9 * ROOT3  # 65.588 m: the east trough's
    assert_flag(result, "last", "beyond", outermost, outermost + 3)


# AC 11: the trough at depth and Loganathan & Poulos.


def mair_trough():
    return gs.sources.transverse_trough(
        golden_tunnel(),
        volume_loss=1 * u.percent,
        trough_width=gs.sources.mair_trough_width(),
        horizontal_movement=gs.sources.constant_volume(),
    )


def loganathan_poulos():
    return gs.sources.loganathan_poulos(
        golden_tunnel(),
        equivalent_ground_loss=1 * u.percent,
        poisson_ratio=0.5,
        limit_angle=45 * u.degree,
    )


def outermost_offsets(source, depth):
    """The outermost critical offsets within 3 i, from a line 20 i long."""
    width = source.feature_length(start=(-1.0, 0.0, depth), end=(1.0, 0.0, depth))
    half = 10 * width
    critical = source.critical_distances(
        start=(-half, 0.0, depth), end=(half, 0.0, depth)
    )
    offsets = critical - half
    extent = source.trough_extent(
        start=(-half, 0.0, 0.0), end=(half, 0.0, 0.0), multiple=3.0
    )
    low, high = (value - half for value in extent)
    kept = offsets[(offsets >= low) & (offsets <= high)]
    return kept.min(), kept.max()


@pytest.mark.parametrize(
    ("make", "depth"), [(mair_trough, 5.0), (loganathan_poulos, 10.0)]
)
def test_root_found_sources_short_and_long(make, depth):
    source = make()
    low, high = outermost_offsets(source, depth)
    short = profile(utility_across(-3.0, 3.0, depth=depth), source)
    assert set(ends(short)) == {"first", "last"}
    _, where, beyond, extend = read(ends(short)["first"])
    assert where == "beyond"
    assert beyond == pytest.approx(-low - 3, rel=0, abs=PRINTED)
    assert extend == pytest.approx(-low, rel=0, abs=PRINTED)
    _, where, beyond, _ = read(ends(short)["last"])
    assert beyond == pytest.approx(high - 3, rel=0, abs=PRINTED)
    search = search_ends(utility_across(-3.0, 3.0, depth=depth), source)
    assert np.any(np.isclose(search.critical, low + 3, rtol=0, atol=1e-6))
    assert np.any(np.isclose(search.critical, high + 3, rtol=0, atol=1e-6))
    long = profile(utility_across(-45.0, 45.0, depth=depth), source)
    assert ends(long) == {}


# AC 12: a building's profile.


def test_a_building_has_no_end_flag():
    building = gs.buildings.Building(
        building_id="B-1",
        vertices=[(-3.0, 0.0), (3.0, 0.0)],
        foundation_depth=0.0,
        height=5.0,
    )
    result = profile(building, surface_trough_with_width(9))
    assert end_flags(result.warnings) == ()
    assert "end_margin" not in {entry.name for entry in result.inputs}


# AC 14: the constants are recorded.


def test_the_constants_are_recorded():
    result = profile(utility_across(-3.0, 3.0), surface_trough_with_width(9))
    inputs = {entry.name: entry for entry in result.inputs}
    expected = {
        "end_margin": (3.0, "m"),
        "end_search_multiple": (3.0, "dimensionless"),
        "end_search_reach": (100.0, "m"),
    }
    for name, (value, unit) in expected.items():
        assert inputs[name].kind == "constant or setting"
        assert inputs[name].value.m_as(unit) == value


# AC 15: a sloping utility.


def test_a_gently_sloping_utility_follows_cases_6_and_7():
    # Rising 1/6 m over 6 m in plan to 0.5 m deep: the surface is 18 m past
    # the last vertex in plan, offset 21 m, past every critical point of i = 9 m.
    rise = 1 / 6
    short = profile(
        utility_across(-3.0, 3.0, depth=0.5 + rise, end_depth=0.5),
        surface_trough_with_width(9),
    )
    horizontal = 6 / math.hypot(6, rise)
    for end in ("first", "last"):
        _, where, beyond, extend = read(ends(short)[end])
        assert where == "beyond"
        assert beyond == pytest.approx((9 * ROOT3 - 3) / horizontal, abs=PRINTED)
        assert extend == pytest.approx((9 * ROOT3 - 3) / horizontal + 3, abs=PRINTED)
    long = profile(
        utility_across(-25.0, 30.0, depth=0.5 + 55 / 36 * rise, end_depth=0.5),
        surface_trough_with_width(10),
    )
    assert ends(long) == {}


def test_a_rising_utility_is_searched_only_below_the_surface():
    # Rising 1/18 per m in plan to 0.5 m deep: the surface is 9 m past the last
    # vertex in plan, offset 12 m, so i = 9 m is found and sqrt(3) i isn't.
    utility = utility_across(-3.0, 3.0, depth=0.5 + 6 / 18, end_depth=0.5)
    source = surface_trough_with_width(9)
    search = search_ends(utility, source)
    horizontal = 6 / math.hypot(6, 6 / 18)
    assert np.isclose(search.after, 9 / horizontal, rtol=0, atol=1e-6)
    result = profile(utility, source)
    _, where, beyond, _ = read(ends(result)["last"])
    assert where == "beyond"
    assert beyond == pytest.approx(6 / horizontal, abs=PRINTED)
    assert (
        "The search past that vertex stopped where the utility's line reaches the "
        f"ground surface, {9 / horizontal:.3f} m past it" in ends(result)["last"].reason
    )


def test_a_descending_utility_stops_at_the_crown():
    # Descending toward the tunnel (crown 17 m) from 15 m: the extension past
    # the last vertex stops at 17 m deep, short of the bore.
    utility = utility_across(-30.0, -3.0, depth=13.0, end_depth=15.0)
    search = search_ends(utility, mair_trough())
    rate = 2 / math.hypot(27, 2)
    assert np.isclose(search.after, 2 / rate, rtol=0, atol=1e-6)


# The search's reach.


def test_a_nearly_parallel_utility_is_searched_100_m_past_its_ends():
    # 10 degrees to the tunnel: the offset changes by sin(10 deg) per m, so
    # 3 i = 30 m of offset is 173 m along it; the search stops at 100 m.
    utility = utility_across(-1.0, 1.0, angle=80.0)
    result = profile(utility, surface_trough_with_width(10))
    search = search_ends(utility, surface_trough_with_width(10))
    assert np.isclose(search.before, 100.0, rtol=0, atol=1e-6)
    assert np.isclose(search.after, 100.0, rtol=0, atol=1e-6)
    for end in ("first", "last"):
        assert "The search past that vertex stopped 100 m past it in plan" in (
            ends(result)[end].reason
        )


# AC 16: no horizontal movement changes no end flag.


@pytest.mark.parametrize(
    ("start", "end", "width"), [(-3.0, 3.0, 9), (-25.0, 30.0, 10)], ids=["6", "7"]
)
def test_none_changes_no_end_flag(start, end, width):
    with_method = profile(utility_across(start, end), surface_trough_with_width(width))
    without = profile(
        utility_across(start, end), surface_trough_with_width(width, None)
    )
    assert end_flags(without.warnings) == end_flags(with_method.warnings)
