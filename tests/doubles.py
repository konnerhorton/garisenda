"""Test doubles shared by the tests.

On ``pythonpath`` (pyproject.toml), so a test imports it as ``doubles``.
"""

import math

import numpy as np

import garisenda as gs
from garisenda._inputs import record

LINEAR_DOUBLE_NAME = "test double: i = k (z0 - z)"


def linear_width_double(k):
    """A trough width i = k (z0 - z), for tests only: no source gives it.

    The tests that check assessments against hand values worked on a width
    linear in depth with (c0, c1) = (0, k) keep them on this double. They check
    the assessments, not the width; garisenda's own width methods are tested
    against their sources.
    """
    k, k_record = record(
        "trough_width_parameter",
        k,
        kind="design judgment",
        unit="dimensionless",
        plain_number="read as SI",
    )
    k = float(k)
    return gs.sources.TroughWidth(
        name=LINEAR_DOUBLE_NAME,
        resolve=lambda axis_depth, diameter: (0.0, k),
        depth_volume_ratio=1.0,
        range_flags=(),
        unchecked=(),
        crown_limit_by_garisenda=True,
        constant_volume_assumptions=(),
        inputs=(k_record,),
        equations=("i(z) = k (z0 - z)",),
        source="A test double.",
        assumptions=(),
    )


def eight_functions(source, distance, start, end):
    """d/ds, d2/ds2 of along, vertical, lateral and d3/ds3 of vertical, lateral.

    Returned with each function's scale: the largest of its order over the
    samples and directions, or the largest displacement over f^n for order n,
    as `find_critical_distances` takes it.
    """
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
    order = np.array([0, 0, 0, 1, 1, 1, 2, 2])
    return values, np.array(scales)[order]


STRAIN_LIMIT = gs.units.Quantity(1000, "µε")


def continuous_check(profile):
    """check_continuous_pipe, greenfield, with 1000 ue strain limits."""
    return gs.check_continuous_pipe(
        profile,
        interval=1.0,
        interaction="greenfield",
        tensile_strain_limit=STRAIN_LIMIT,
        compressive_strain_limit=STRAIN_LIMIT,
        bending_strain_limit=STRAIN_LIMIT,
        radius_of_curvature_limit=1000 * gs.units.m,
    )


def jointed_check(profile):
    """check_jointed_pipe on 4 m spun grey iron, with Table 2's water-main limits."""
    return gs.check_jointed_pipe(
        profile,
        pipe_lengths={("spun_grey_iron", 0.3): 4.0},
        pipe_type="spun_grey_iron",
        interaction="greenfield",
        joint_rotation_limit=1.5 * gs.units.degree,
        joint_pullout_limit=15 * gs.units.mm,
        tensile_strain_limit=STRAIN_LIMIT,
        compressive_strain_limit=STRAIN_LIMIT,
        bending_strain_limit=STRAIN_LIMIT,
        radius_of_curvature_limit=1000 * gs.units.m,
    )


def building_check(profile):
    """check_building with the presets, a Timoshenko beam and no cut-off."""
    limits = gs.presets.preliminary_assessment_limits()
    return gs.check_building(
        profile,
        beam_method=gs.buildings.timoshenko_beam(),
        youngs_to_shear_modulus_ratio=2.6,
        category_limits=gs.presets.damage_categories(),
        cutoff=gs.buildings.no_cutoff(),
        settlement_limit=limits.settlement,
        slope_limit=limits.slope,
        acceptable_category=2,
        interaction="greenfield",
    )


# Golden case G of the horizontal-movement spec: z0 = 20 m, D = 6 m, V_L = 1 %;
# the surface trough with k = 0.5 has i = 10 m and S_max = 11.280 mm.
G_TROUGH_WIDTH = 10.0
G_MAXIMUM_SETTLEMENT = 11.280e-3
G_SLOPE_AT_I = 6.8416e-4
G_CURVATURE_AT_AXIS = -1.1280e-4


def golden_tunnel(**changes):
    """Case G's tunnel: on the y axis, z0 = 20 m, D = 6 m."""
    arguments = {
        "reference_point": (0, 0),
        "azimuth": 0 * gs.units.degree,
        "diameter": 6.0,
        "axis_depth": 20.0,
    }
    arguments.update(changes)
    return gs.sources.IdealizedTunnel(**arguments)


def surface_trough(horizontal_movement, tunnel=None):
    """Case G's surface trough, k = 0.5, V_L = 1 %."""
    return gs.sources.transverse_surface_trough(
        tunnel or golden_tunnel(),
        volume_loss=1 * gs.units.percent,
        trough_width_parameter=0.5,
        horizontal_movement=horizontal_movement,
    )


def trough_at_depth(horizontal_movement, tunnel=None, width=None):
    """Case G's tunnel with the trough at depth, Mair's width unless given."""
    return gs.sources.transverse_trough(
        tunnel or golden_tunnel(),
        volume_loss=1 * gs.units.percent,
        trough_width=width or gs.sources.mair_trough_width(),
        horizontal_movement=horizontal_movement,
    )


def golden_line(start, end, utility_id="G-1"):
    """A 0.3 m utility from (station, offset, depth) ends, about case G's tunnel."""
    t = golden_tunnel()

    def point(station, offset, depth):
        return [
            t.reference_x + station * t.tangent[0] + offset * t.normal[0],
            t.reference_y + station * t.tangent[1] + offset * t.normal[1],
            depth,
        ]

    return gs.utilities.Utility(
        utility_id=utility_id,
        vertices=np.array([point(*start), point(*end)]),
        diameter=0.3,
    )


def drawn_lines(axs):
    """Each panel's lines by gid, as (x, y) arrays, for comparing two figures.

    A gid drawn more than once (a zone end on each zone) is keyed by its
    occurrence too: ``zone_end``, ``zone_end#1`` and so on.
    """
    panels = []
    for ax in axs:
        lines = {}
        for item in ax.get_lines():
            gid = item.get_gid()
            if not gid:
                continue
            key, count = gid, 1
            while key in lines:
                key, count = f"{gid}#{count}", count + 1
            lines[key] = (np.asarray(item.get_xdata()), np.asarray(item.get_ydata()))
        panels.append(lines)
    return panels


def not_given_notes(ax):
    """The texts of a panel's notes that something isn't given, by gid."""
    return {
        item.get_gid(): item.get_text()
        for item in ax.texts
        if str(item.get_gid()).startswith("not_given:")
    }


def assert_drawn_as_with_the_method(without, method, missing):
    """Every line but those in `missing` (panel, gid) is drawn as with the method.

    Lines are compared at the stations drawn without it, each matched to the
    method's at the same distance (within 1e-9 m).
    """
    for panel, (lines, expected) in enumerate(
        zip(drawn_lines(without), drawn_lines(method), strict=True)
    ):
        absent = {gid for where, gid in missing if where == panel}
        assert set(lines) == set(expected) - absent, panel
        for gid, (x, y) in lines.items():
            # Without horizontal movement, its critical points aren't stations:
            # every station drawn is one of the method's, with the same value.
            other_x, other_y = expected[gid]
            if len(x) == len(other_x):
                np.testing.assert_array_equal(x, other_x, err_msg=gid)
                np.testing.assert_allclose(
                    y, other_y, rtol=1e-12, atol=1e-15, err_msg=gid
                )
                continue
            nearest = np.abs(np.asarray(x, dtype=float)[:, None] - other_x).argmin(1)
            np.testing.assert_allclose(x, other_x[nearest], rtol=0, atol=1e-9)
            np.testing.assert_allclose(
                y, other_y[nearest], rtol=1e-12, atol=1e-15, err_msg=gid
            )


def is_unchecked_range(flag):
    """Whether a flag is a source's flag for its unchecked validity ranges."""
    return flag.verdict == "within" and flag.reason.startswith(
        "No validity range is checked for "
    )


def without_unchecked_range(flags):
    """The flags other than the sources' flags for unchecked validity ranges."""
    return tuple(flag for flag in flags if not is_unchecked_range(flag))


def is_end_flag(flag):
    """Whether a flag is a utility's flag for an end short of the trough's peaks."""
    return flag.verdict == "marginal" and flag.limit.startswith(
        "every peak or sign change of the trough"
    )


def end_flags(flags):
    """A utility's end flags among some flags."""
    return tuple(flag for flag in flags if is_end_flag(flag))


def surface_trough_with_width(width, horizontal_movement="toward axis", tunnel=None):
    """The surface trough with k = 0.5, V_L = 1 % and z0 = 2 i, D = 6 m.

    ``width`` 9 or 10 gives the unchecked-limits spec's i = 9 m or i = 10 m.
    """
    if horizontal_movement == "toward axis":
        horizontal_movement = gs.sources.toward_axis()
    return gs.sources.transverse_surface_trough(
        tunnel or golden_tunnel(axis_depth=2 * width),
        volume_loss=1 * gs.units.percent,
        trough_width_parameter=0.5,
        horizontal_movement=horizontal_movement,
    )


def utility_across(start_offset, end_offset, *, angle=0.0, depth=0.0, end_depth=None):
    """A utility over case G's tunnel axis (on the y axis), by offsets.

    It runs at `angle` degrees to the tunnel's normal, through the axis, from
    `start_offset` to `end_offset`, so it is (end - start) / cos(angle) long;
    level at `depth` unless `end_depth` is given for its last vertex.
    """
    a = math.radians(angle)
    direction = np.array([1.0, math.tan(a)])
    first = start_offset * direction
    last = end_offset * direction
    return gs.utilities.Utility(
        utility_id="U-1",
        vertices=[
            (first[0], first[1], depth),
            (last[0], last[1], depth if end_depth is None else end_depth),
        ],
        diameter=0.3,
    )


def twin_troughs(width=9.0, offset=50.0):
    """Two surface troughs, i = `width` each, axes at offsets -offset and +offset."""
    return gs.superpose(
        west=surface_trough_with_width(
            width,
            tunnel=golden_tunnel(reference_point=(-offset, 0), axis_depth=2 * width),
        ),
        east=surface_trough_with_width(
            width,
            tunnel=golden_tunnel(reference_point=(offset, 0), axis_depth=2 * width),
        ),
    )
