"""Where a utility ends short of the trough's peaks: the search past its ends."""

import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import pandas as pd

from garisenda._asset import Asset
from garisenda.sources._movement import Flag, Source, worst
from garisenda.sources._superposition import tunnels
from garisenda.sources._tunnel import IdealizedTunnel

# SPEC §8.3; the margin is provisional, and the reach and the crown stop are
# provisional until real alignments (TODO #43).
END_MARGIN = 3.0
"""Distance in m inside a utility's end within which a critical point flags it."""
END_SEARCH_MULTIPLE = 3.0
"""How far past a utility's ends the search runs, in trough widths of any axis."""
END_SEARCH_REACH = 100.0
"""The farthest in m, in plan, the search runs past a utility's end."""
PROBE_END_TOLERANCE = 1e-9
"""Distance in m within which the trough's extent reaches the probe's end."""

END_LIMIT = (
    f"every peak or sign change of the trough at least {END_MARGIN:g} m inside the "
    f"utility's ends ({END_MARGIN:g} m is provisional)"
)
BEYOND = (
    "The trough's quantities peak or change sign {distance:.3f} m beyond the "
    "utility's {end} vertex, where nothing is checked, so its largest values may "
    "lie past that end."
)
INSIDE = (
    "The trough's quantities peak or change sign {distance:.3f} m inside the "
    "utility's {end} vertex, closer than {margin:g} m, so its largest values "
    "may lie past that end."
)
EXTEND = (
    " Extend it past its {end} vertex by at least {extend:.3f} m, so that point "
    "is {margin:g} m inside it."
)
STOPPED = (
    " The search past that vertex stopped {where}, so any peak farther out "
    "wasn't searched."
)
REACH = f"{END_SEARCH_REACH:g} m past it in plan"
SURFACE = (
    "where the utility's line reaches the ground surface, {distance:.3f} m past it"
)
CROWN = "at the shallowest tunnel crown, {distance:.3f} m past it"
BORE = "short of a tunnel's bore, {distance:.3f} m past it"

PROBE_DEPTH = 0.0
"""Depth in m of the level line on which the trough's extent is found."""
BORE_CLEARANCE = 1e-6
"""Distance in m short of a bore at which an extension stops."""

FloatArray = npt.NDArray[np.float64]


@dataclass(frozen=True)
class EndSearch:
    """The search for critical points past a utility's ends.

    Distances are along the utility, in m, from its first vertex: negative
    before it, more than its length L after its last.

    Attributes
    ----------
    before, after : float
        How far the line was extended before the first vertex and after the
        last, both >= 0.
    critical : numpy.ndarray
        The source's critical distances on the extended line, sorted.
    extent : tuple of two floats, or None
        Where the extended line is within the search's trough widths of any
        axis, or None if it never is. Only critical distances within it can
        flag an end.
    stopped_before, stopped_after : str
        Where that side's extension was cut short of the extent, by the
        search's reach, the ground surface, a crown or a bore, as a phrase
        for the flag's reason; empty if it wasn't.
    """

    before: float
    after: float
    critical: FloatArray
    extent: tuple[float, float] | None
    stopped_before: str
    stopped_after: str


def search_ends(asset: Asset, source: Source) -> EndSearch:
    """Return the source's critical distances on a utility extended past its ends.

    1. The extent: the source's `trough_extent` with 3 trough widths on a
       probe, the utility's plan line extended 100 m past each end, level at
       the ground surface (where every phase-1 trough is at least as wide as
       below it, and which every source answers whatever the utility's
       slope). Plan distances become distances along the utility by its
       horizontal fraction. An end already beyond the extent isn't extended.
    2. A sloping utility's rising extension stops at the ground surface and
       its descending one at the shallowest crown of the source's tunnels;
       an extension stops short of any bore it would enter.
    3. One `critical_distances` call over the whole extended line, so a
       root-finding source scales its tail filter on the trough's peak.

    Raises
    ------
    ValueError
        The source's, if it can't evaluate the extended line.
    """
    start, end = (np.asarray(vertex, dtype=np.float64) for vertex in asset.vertices)
    length = float(np.linalg.norm(end - start))
    a = (end - start) / length
    horizontal = math.hypot(a[0], a[1])
    plan = np.array([a[0], a[1], 0.0]) / horizontal
    plan_length = length * horizontal

    probe_start = np.array([start[0], start[1], PROBE_DEPTH]) - END_SEARCH_REACH * plan
    probe_end = probe_start + (plan_length + 2 * END_SEARCH_REACH) * plan
    found = source.trough_extent(
        start=probe_start, end=probe_end, multiple=END_SEARCH_MULTIPLE
    )
    if found is None:
        before = after = 0.0
        extent = None
        stopped_before = stopped_after = ""
    else:
        low, high = (value - END_SEARCH_REACH for value in found)
        before_plan = -low if low < 0 <= high else 0.0
        after_plan = high - plan_length if low <= plan_length < high else 0.0
        # The source measures the probe again, so its ends can be an ulp off.
        reached_before = before_plan > 0 and found[0] <= PROBE_END_TOLERANCE
        reached_after = after_plan > 0 and found[1] >= (
            plan_length + 2 * END_SEARCH_REACH - PROBE_END_TOLERANCE
        )
        before, stopped_before = _stop(start, -a, before_plan / horizontal, source)
        after, stopped_after = _stop(end, a, after_plan / horizontal, source)
        stopped_before = stopped_before or (REACH if reached_before else "")
        stopped_after = stopped_after or (REACH if reached_after else "")
        extent = (low / horizontal, high / horizontal)

    critical = np.asarray(
        source.critical_distances(start=start - before * a, end=end + after * a),
        dtype=np.float64,
    )
    return EndSearch(
        before=before,
        after=after,
        critical=np.sort(critical - before),
        extent=extent,
        stopped_before=stopped_before,
        stopped_after=stopped_after,
    )


def end_flags(
    search: EndSearch, length: float, distance: FloatArray
) -> tuple[Flag, ...]:
    """Return a ``"marginal"`` flag for each end that stops short of a critical point.

    An end is flagged when a critical distance within the search's extent
    lies beyond it, or less than 3 m inside it. The flag's points are the
    rows within 3 m of that end; its reason says where the outermost such
    point is and how far to extend the utility.

    Parameters
    ----------
    search : EndSearch
        The search past the utility's ends.
    length : float
        L, the utility's length in m.
    distance : numpy.ndarray
        The rows' distances along the utility, in m.
    """
    if search.extent is None:
        return ()
    low, high = search.extent
    critical = search.critical[(search.critical >= low) & (search.critical <= high)]
    flags = []
    # Past each end, in m: positive beyond it, negative inside it.
    for name, past, rows, stopped in (
        ("first", -critical, distance <= END_MARGIN, search.stopped_before),
        (
            "last",
            critical - length,
            distance >= length - END_MARGIN,
            search.stopped_after,
        ),
    ):
        near = past[past > -END_MARGIN]
        if near.size == 0:
            continue
        outermost = float(np.max(near))
        if outermost > 0:
            reason = BEYOND.format(distance=outermost, end=name)
        else:
            reason = INSIDE.format(distance=-outermost, end=name, margin=END_MARGIN)
        reason += EXTEND.format(
            end=name, extend=outermost + END_MARGIN, margin=END_MARGIN
        )
        if stopped:
            reason += STOPPED.format(where=stopped)
        flags.append(
            Flag("marginal", reason, END_LIMIT, tuple(np.flatnonzero(rows).tolist()))
        )
    return tuple(flags)


def with_end_flags(values: pd.DataFrame, flags: tuple[Flag, ...]) -> pd.DataFrame:
    """Return the rows with ``verdict`` at least ``"marginal"`` at the flags' points."""
    if not flags:
        return values
    values = values.copy()
    verdict = values["verdict"].to_numpy(dtype=str).astype(object)
    for flag in flags:
        for point in flag.points:
            verdict[point] = worst([verdict[point], flag.verdict])
    values["verdict"] = verdict.astype(str)
    return values


def _stop(
    vertex: FloatArray, direction: FloatArray, wanted: float, source: Source
) -> tuple[float, str]:
    """Return how far a line may run from a vertex, and what stopped it short.

    It stops at the ground surface if it rises, at the shallowest crown of the
    source's tunnels if it descends, and short of any bore it would enter.
    """
    if wanted <= 0:
        return 0.0, ""
    stops = [(wanted, "")]
    rate = float(direction[2])
    depth = float(vertex[2])
    found = [tunnel for _, tunnel in tunnels({"source": source})]
    if rate < 0:  # rising toward the surface
        stops.append((depth / -rate, SURFACE))
    elif rate > 0 and found:  # descending toward the tunnels
        crown = min(tunnel.axis_depth - tunnel.diameter / 2 for tunnel in found)
        stops.append(((crown - depth) / rate, CROWN))
    for tunnel in found:
        entry = _bore_entry(tunnel, vertex, direction)
        if entry is not None:
            stops.append((entry - BORE_CLEARANCE, BORE))
    allowed, why = min(stops, key=lambda stop: stop[0])
    allowed = max(0.0, allowed)
    return allowed, why.format(distance=allowed)


def _bore_entry(
    tunnel: IdealizedTunnel, vertex: FloatArray, direction: FloatArray
) -> float | None:
    """Return the distance from a vertex along a direction to a bore, if it meets one.

    The point's offset from the axis and its depth are linear in distance t,
    so |(o(t), z(t) - z0)| = D/2 is a quadratic in t.
    """
    _, offsets = tunnel.station_offset(
        x=np.array([vertex[0], vertex[0] + direction[0]]),
        y=np.array([vertex[1], vertex[1] + direction[1]]),
    )
    o0, o1 = (float(value) for value in np.atleast_1d(offsets))
    z0 = float(vertex[2]) - tunnel.axis_depth
    do, dz = o1 - o0, float(direction[2])
    radius = tunnel.diameter / 2
    qa = do**2 + dz**2
    qb = 2 * (o0 * do + z0 * dz)
    qc = o0**2 + z0**2 - radius**2
    if qa == 0:
        return None
    discriminant = qb**2 - 4 * qa * qc
    if discriminant <= 0:
        return None
    root = math.sqrt(discriminant)
    first, second = (-qb - root) / (2 * qa), (-qb + root) / (2 * qa)
    if second <= 0:
        return None
    return max(first, 0.0)
