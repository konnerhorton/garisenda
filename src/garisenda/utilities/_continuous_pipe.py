"""Strain checks for a continuous pipe."""

import math
from typing import Any

import numpy as np
import pandas as pd

from garisenda._checks import (
    TIE,
    FloatArray,
    add_stations,
    along_line,
    check_utilization,
    extreme,
    interval_assumption,
    read_interaction,
    read_limits,
    read_profile,
    unlimited_assumption,
)
from garisenda._inputs import judgments, preset_caveats, record
from garisenda._result import Result, checks_frame
from garisenda.profile._ends import end_flags, search_ends, with_end_flags
from garisenda.profile._movement_profile import (
    MERGE_TOLERANCE,
    profile_rows,
)
from garisenda.sources._critical import (
    _with_distances,
    find_zeros,
    largest,
    largest_displacement,
)
from garisenda.sources._movement import (
    Flag,
    MethodRecord,
    Source,
    Verdict,
    resolved,
    worst,
)
from garisenda.sources._segment import directions
from garisenda.sources._transverse_trough import (
    CRITICAL_DISTANCE_SAMPLING,
    CRITICAL_DISTANCE_TOLERANCE,
)
from garisenda.utilities._utility import Utility

METHOD = MethodRecord(
    "Strain checks for a continuous pipe",
    (
        "axial strain: eps_a = du_a/ds (the along strain; the pipe follows the ground)",
        "bending strain in each plane: eps_b,v = r kappa_v, eps_b,l = r kappa_l, "
        "r = D / 2, kappa = d2w/ds2",
        "resultant curvature: |kappa| = sqrt(kappa_v^2 + kappa_l^2); bending "
        "strain eps_b = r |kappa|",
        "tensile strain: eps_t = max(eps_a, 0) + r |kappa|",
        "compressive strain: eps_c = min(eps_a, 0) - r |kappa|",
        "radius of curvature: R = 1 / |kappa|, infinite where |kappa| = 0",
        "peaks: zeros of d|kappa|^2/ds, d eps_t/ds and d eps_c/ds along the pipe",
        "discrete axial strain: eps_a,d(s) = (u_a(s + h/2) - u_a(s - h/2)) / h",
        "discrete curvature in each plane: kappa_d(s) = (w(s + h) - 2 w(s) + "
        "w(s - h)) / h^2",
        "discrete resultant, bending, combined strains and radius: as above, "
        "from eps_a,d and kappa_d",
        "governing: the worse of the analytical and discrete extremes, per check",
    ),
    "Mechanics, derived by garisenda, not cited (gs.check_continuous_pipe's "
    "docstring states it); the approach after Bracegirdle et al. (1996), pp. "
    "660, 663.",
)

ASSUMPTIONS = (
    "The pipe follows the ground, with no reduction for its stiffness or for "
    "slip: its axial strain is the ground's strain along it and its curvature "
    "the ground's. Soil-structure interaction would reduce "
    "them.",
    "The pipe's section is circular and strain is taken at its outermost "
    "fiber, from the given outside diameter.",
    "Displacements and slopes are small: strain is du_a/ds, without the half "
    "slope squared, and curvature is d2w/ds2, without the factor "
    "(1 + w'^2)^(-3/2).",
    "Combined strain never counts axial strain as helping: compression doesn't "
    "reduce the tensile strain, nor tension the compressive strain.",
)


# Each check: its name, the column it reads, the extreme (+1 the largest
# positive, -1 the most negative, 0 the smallest), its limit and its unit.
CHECKS: tuple[tuple[str, str, int, str, str], ...] = (
    ("axial_tension", "axial_strain", 1, "tensile_strain_limit", "dimensionless"),
    (
        "axial_compression",
        "axial_strain",
        -1,
        "compressive_strain_limit",
        "dimensionless",
    ),
    ("bending", "bending_strain", 1, "bending_strain_limit", "dimensionless"),
    (
        "tensile_strain",
        "tensile_strain",
        1,
        "tensile_strain_limit",
        "dimensionless",
    ),
    (
        "compressive_strain",
        "compressive_strain",
        -1,
        "compressive_strain_limit",
        "dimensionless",
    ),
    (
        "radius_of_curvature",
        "radius_of_curvature",
        0,
        "radius_of_curvature_limit",
        "m",
    ),
)

UNITS = {
    "axial_strain": "dimensionless",
    "vertical_bending_strain": "dimensionless",
    "lateral_bending_strain": "dimensionless",
    "resultant_curvature": "1/m",
    "bending_strain": "dimensionless",
    "tensile_strain": "dimensionless",
    "compressive_strain": "dimensionless",
    "radius_of_curvature": "m",
}

# The analytical columns each check needs at every station to be determined.
NEEDS: dict[str, tuple[str, ...]] = {
    "axial_tension": ("axial_strain",),
    "axial_compression": ("axial_strain",),
    "bending": ("resultant_curvature",),
    "tensile_strain": ("axial_strain", "resultant_curvature"),
    "compressive_strain": ("axial_strain", "resultant_curvature"),
    "radius_of_curvature": ("resultant_curvature",),
}

# What each needed column is, for the flag naming undetermined checks.
NEEDED_WORDS = {
    "axial_strain": "axial strain",
    "resultant_curvature": "the resultant curvature",
    "along": "the movement along the pipe",
    "vertical": "the vertical movement",
    "lateral": "the lateral movement",
}

DISCRETE_UNITS = {
    "discrete_axial_strain": "dimensionless",
    "discrete_vertical_curvature": "1/m",
    "discrete_lateral_curvature": "1/m",
    "discrete_resultant_curvature": "1/m",
    "discrete_bending_strain": "dimensionless",
    "discrete_tensile_strain": "dimensionless",
    "discrete_compressive_strain": "dimensionless",
    "discrete_radius_of_curvature": "m",
}


@judgments(
    interval="it is the span over which practice computes strain from sampled "
    "movements: a short one exaggerates small differences, a long one smooths "
    "the peaks. Pass a length, e.g. interval=1 * gs.units.m.",
    interaction="it says how the pipe interacts with the ground. Phase 1 takes "
    'only interaction="greenfield": the pipe follows the ground.',
    tensile_strain_limit="it depends on the pipe's material and its condition. "
    'Pass a strain, e.g. gs.units.Quantity(1000, "µε"), or None for no limit.',
    compressive_strain_limit="it depends on the pipe's material and its "
    'condition. Pass a strain, e.g. gs.units.Quantity(1000, "µε"), or None for '
    "no limit.",
    bending_strain_limit="it depends on the pipe's material; where none is given "
    "separately, pass the smaller of the tensile and compressive limits, or None "
    "for no limit.",
    radius_of_curvature_limit="it depends on the pipe's material and joints. "
    "Pass a length, e.g. 500 * gs.units.m, or None for no limit.",
)
def check_continuous_pipe(
    profile: Result,
    *,
    interval: object,
    interaction: object,
    tensile_strain_limit: object,
    compressive_strain_limit: object,
    bending_strain_limit: object,
    radius_of_curvature_limit: object,
) -> Result:
    """Check a continuous pipe's strains against the movement profile along it.

    The pipe (welded steel, HDPE, PVC, HDD-installed) follows the ground, so
    its strains come from the profile's exact derivatives. With s the distance
    along the pipe, u_a, w and u_l its displacement along, vertical (positive
    down) and lateral, and r = D / 2 its outside radius:

    - axial strain: eps_a = du_a/ds, the profile's ``along_strain``
      (tension positive);
    - bending strain in each plane: eps_b,v = r kappa_v and
      eps_b,l = r kappa_l, with kappa_v and kappa_l the profile's
      ``vertical_curvature`` and ``lateral_curvature`` (positive hogging);
    - resultant curvature: |kappa| = sqrt(kappa_v^2 + kappa_l^2), and the
      bending strain at the outermost fiber eps_b = r |kappa|: for a circular
      section the fiber at angle phi has strain
      -r (kappa_v cos(phi) + kappa_l sin(phi)), largest at r |kappa|;
    - tensile strain: eps_t = max(eps_a, 0) + r |kappa|;
    - compressive strain: eps_c = min(eps_a, 0) - r |kappa| (negative);
    - radius of curvature: R = 1 / |kappa|, infinite where |kappa| = 0.

    These are derived here, not cited, from the definition of strain, plane
    sections and the geometry of a circle: strain is the change in length over
    the original length, and a fiber y from the neutral axis of a beam bent to
    radius R has strain y / R. The approach, that the pipe follows the ground
    and its strains come from differentiating the displacements, and that
    combined tensile strain is bending plus axial, is Bracegirdle et al.
    (1996), pp. 660, 663.

    The resultant curvature and the combined strains peak where none of the
    source's critical distances are (on an oblique pipe, between the peaks of
    kappa_v and kappa_l), so the check adds rows at the zeros of d|kappa|^2/ds,
    d eps_t/ds and d eps_c/ds, found by root-finding on the source's exact
    derivatives as the source's critical distances are (sampled at 1/8 of its
    feature length, refined to 1e-9 m). They are marked ``critical``.

    Each value is also computed discretely, as practice does from movements
    sampled at an interval h, at every row s, from the source evaluated on the
    pipe's line:

    - axial strain: eps_a,d(s) = (u_a(s + h/2) - u_a(s - h/2)) / h;
    - curvature in each plane, the second difference:
      kappa_d(s) = (w(s + h) - 2 w(s) + w(s - h)) / h^2, which is the
      curvature of the circle through the three displaced points with the
      same small-slope approximation as the analytical curvature;
    - the resultant, bending, combined strains and radius from these, as
      above.

    The discrete values are averages of the analytical ones over the span, so
    in each plane the discrete peak is never the larger. Each check is
    governed by the worse of its analytical and discrete extremes, and both
    are reported with their difference, which shows when the interval is too
    coarse. A row with a sample beyond an end (by more than 1 um) has no
    discrete value; the pipe is not assumed to continue past its ends.

    Parameters
    ----------
    profile : Result
        A movement profile from `garisenda.movement_profile`, which keeps its
        source and utility.
    interval : length
        The span h over which discrete strain is computed, in m if a plain
        number. A design judgment with no default; must be positive.
    interaction : {"greenfield"}
        The soil-structure interaction. A design judgment with no default;
        Phase 1 takes only ``"greenfield"``, the pipe follows the ground.
    tensile_strain_limit, compressive_strain_limit : strain or None
        The largest tensile and compressive strains allowed, as magnitudes
        (zero allows none). Pint quantities only (``0.1 * gs.units.percent``,
        ``gs.units.Quantity(1000, "µε")``); a plain number is refused. Design
        judgments with no default; ``None`` means no limit.
    bending_strain_limit : strain or None
        The largest bending strain allowed, as for the strain limits. A
        judgment of its own, because some materials are given a bending limit
        separate from the axial and combined ones; where none is, pass
        ``min(tensile, compressive)``.
    radius_of_curvature_limit : length or None
        The smallest radius of curvature allowed, in m if a plain number.
        ``None`` means no limit.

    Returns
    -------
    Result
        ``analysis`` is ``"continuous_pipe_check"`` and ``subject`` the
        utility's id. ``values`` has every column of the profile, with the
        added rows at the peaks, and, with units in ``attrs["units"]``:

        - ``axial_strain`` (dimensionless): the pipe's, equal to
          ``along_strain`` while greenfield;
        - ``vertical_bending_strain``, ``lateral_bending_strain``
          (dimensionless): r kappa, signed as the curvature;
        - ``resultant_curvature`` (1/m) and ``bending_strain``
          (dimensionless);
        - ``tensile_strain``, ``compressive_strain`` (dimensionless);
        - ``radius_of_curvature`` (m), infinite where the pipe is straight;
        - ``discrete_axial_strain``, ``discrete_vertical_curvature``,
          ``discrete_lateral_curvature``, ``discrete_resultant_curvature``,
          ``discrete_bending_strain``, ``discrete_tensile_strain``,
          ``discrete_compressive_strain``, ``discrete_radius_of_curvature``:
          the discrete values, in the same units, NaN where a row has none.

        ``checks`` has one row per check, in this order, each checked against
        its limit:

        - ``axial_tension``: the largest positive eps_a, against the tensile
          limit;
        - ``axial_compression``: the most negative eps_a, against the
          compressive limit;
        - ``bending``: the largest eps_b, against the bending limit;
        - ``tensile_strain``: the largest eps_t, against the tensile limit;
        - ``compressive_strain``: the most negative eps_c, against the
          compressive limit;
        - ``radius_of_curvature``: the smallest R, against the radius limit.

        Each check's ``analytical`` and ``discrete`` values are the extremes
        of its two columns, with their distances; ``value`` is the worse (the
        larger in size, or the smaller radius), ``governed_by`` says which
        (``"analytical"`` on a tie within 1e-9 or with no discrete value),
        and ``difference`` is discrete - analytical, in the check's unit.
        Utilization is |value| / limit, or limit / R for the radius, and
        ``passes`` is utilization <= 1. A check with no limit has ``limit``
        and ``utilization`` NaN and ``passes`` NA. A zero limit allows
        nothing: a nonzero value has utilization infinity and fails. If no
        row has a value of the check's sign, its value and distance are NaN
        and it passes. Equal
        extremes, within 1e-9, go to the smallest distance. The method,
        assumptions and inputs are the profile's with this check's added;
        validity and warnings are the recomputed profile's, plus a
        ``"within"`` flag naming the rows with no discrete value and why
        (the ends flag: it is about the discrete values, not the trough).

        As on the profile, an end of the utility with a peak of the trough
        beyond it or less than 3 m inside it is flagged ``"marginal"`` at the
        rows within 3 m of it, and the result is ``"marginal"``: the largest
        strains may lie past that end, so a check that passes may not pass on
        a longer pipe. ``passes`` isn't changed by it. The flag says how far
        to extend the utility.

        Where the source gives no horizontal movement (a trough made with
        ``horizontal_movement=None``), the profile columns that depend on it
        are NaN, and so are the values computed from them. A check is then
        not determined if its analytical value is missing at any row, since
        the extreme over the other rows could miss the peak: axial tension
        and compression and the two combined strains where axial strain
        isn't given, bending and radius where the resultant curvature isn't
        (on a pipe that is oblique to a tunnel or changes depth). Such a
        check has ``value``, its distances, ``analytical``, ``discrete`` and
        ``utilization`` NaN, ``governed_by`` and ``passes`` NA, even with a
        zero limit: not determined is never a pass. A further ``"within"``
        flag names those checks and the rows lacking the values; the ends
        flag covers only the rows within reach of an end.

    Raises
    ------
    TypeError
        If a judgment is missing, `profile` isn't a movement profile, or a
        strain limit is a plain number.
    ValueError
        If `interaction` isn't ``"greenfield"``, the interval isn't positive,
        a limit is negative, or the source can't evaluate a point (naming the
        utility and the distances).

    Notes
    -----
    Assumed, and recorded on the result: the pipe follows the ground (no
    soil-structure interaction), its section is circular with strain at the
    outermost fiber, displacements and slopes are small, and axial strain
    never helps the combined strains.
    """
    utility, source = read_profile(profile, "check_continuous_pipe", Utility)
    interval_m, interval_record = record(
        "interval",
        interval,
        kind="design judgment",
        unit="m",
        plain_number="read as SI",
    )
    interval_m = float(interval_m)
    if not (math.isfinite(interval_m) and interval_m > 0):
        raise ValueError(f"interval must be positive, not {interval_m} m.")
    interaction_record = read_interaction(interaction)
    limits, limit_records = read_limits(
        tensile_strain_limit=tensile_strain_limit,
        compressive_strain_limit=compressive_strain_limit,
        bending_strain_limit=bending_strain_limit,
        radius_of_curvature_limit=radius_of_curvature_limit,
    )
    values, flags, validity, checks = barrel(
        profile, utility, source, interval_m, limits
    )

    assumptions = [
        *ASSUMPTIONS,
        interval_assumption(interval_m, f"an interval h = {interval_m:g} m"),
        *unlimited_assumption(limits),
        *preset_caveats(
            interval,
            interaction,
            tensile_strain_limit,
            compressive_strain_limit,
            bending_strain_limit,
            radius_of_curvature_limit,
        ),
    ]
    return Result(
        analysis="continuous_pipe_check",
        subject=utility.utility_id,
        values=values,
        checks=checks,
        method=(*profile.method, METHOD),
        assumptions=(*profile.assumptions, *assumptions),
        inputs=(
            *profile.inputs,
            interval_record,
            interaction_record,
            *limit_records,
        ),
        validity=validity,
        warnings=flags,
        source=source,
        asset=utility,
    )


def barrel(
    profile: Result,
    utility: Utility,
    source: Source,
    interval: float,
    limits: dict[str, float],
    *,
    extra_peaks: FloatArray | None = None,
    ends_reason: str = "",
    extra_needs: dict[str, tuple[str, ...]] | None = None,
) -> tuple[pd.DataFrame, tuple[Flag, ...], Verdict, pd.DataFrame]:
    """Return the barrel's values, flags, validity and six checks at `interval`.

    The rows are the profile's stations, the peaks `_peaks` finds and
    `extra_peaks`, all marked critical. The profile's end flags (an end short
    of the trough's peaks) are found again at these rows and follow the
    source's flags. `ends_reason` is added to the ends flag's reason.
    `extra_needs` names the caller's own checks and the columns they need,
    so the flag naming undetermined checks covers them too.
    """
    radius = utility.diameter / 2
    peaks = _peaks(utility, source, radius)
    if extra_peaks is not None:
        peaks = np.concatenate([peaks, extra_peaks])
    distance, is_critical = add_stations(
        profile.values["distance"].to_numpy(dtype=np.float64),
        profile.values["critical"].to_numpy(dtype=bool),
        peaks,
    )
    values, flags, validity = profile_rows(utility, source, distance, is_critical)
    # The profile's end flags, at this check's rows: searched again, since a
    # flag can't say which end it is when both cover every row.
    start, end = (np.asarray(vertex, dtype=np.float64) for vertex in utility.vertices)
    short_ends = end_flags(
        search_ends(utility, source), float(np.linalg.norm(end - start)), distance
    )
    values = with_end_flags(values, short_ends)
    values = _with_strains(values, radius)
    values = _with_discrete(values, utility, source, interval, radius)
    ends = _ends_flag(values, interval, ends_reason)
    checks = _checks(values, limits)
    added = [*short_ends, ends]
    undetermined = undetermined_flag(values, NEEDS | (extra_needs or {}))
    if undetermined is not None:
        added.append(undetermined)
    verdict = worst([validity, *(flag.verdict for flag in added)])
    return values, (*flags, *added), verdict, checks


def determined(values: pd.DataFrame, columns: tuple[str, ...]) -> bool:
    """Return whether every station has a value in each of `columns`."""
    return not bool(values[list(columns)].isna().to_numpy().any())


def undetermined_flag(
    values: pd.DataFrame, needs: dict[str, tuple[str, ...]]
) -> Flag | None:
    """Flag the checks that a value missing at some station leaves undetermined.

    `needs` maps each check to the columns it needs at every station. The
    flag names the checks, grouped by what is missing, and covers the
    stations where it is; None if every check is determined.
    """
    groups: dict[tuple[str, ...], list[str]] = {}
    for check, columns in needs.items():
        missing = tuple(
            column for column in columns if not determined(values, (column,))
        )
        if missing:
            groups.setdefault(missing, []).append(check)
    if not groups:
        return None
    parts = [
        f"{_listed(checks)}, since {_listed([NEEDED_WORDS[c] for c in missing])} "
        "isn't given at every station"
        for missing, checks in groups.items()
    ]
    lacking = sorted({column for missing in groups for column in missing})
    rows = values[lacking].isna().any(axis=1).to_numpy()
    return Flag(
        "within",
        f"Not determined: {'; '.join(parts)}. The source gives no horizontal "
        "movement there, so these values are NaN: a check that needs a value "
        "missing at any station has value and utilization NaN and passes NA, "
        "never a pass. The other checks are determined as usual.",
        "values the checks need, given at every station",
        tuple(int(index) for index in np.flatnonzero(rows)),
    )


def _listed(words: list[str]) -> str:
    """Return the words joined with commas and a final "and"."""
    if len(words) == 1:
        return words[0]
    return f"{', '.join(words[:-1])} and {words[-1]}"


def _peaks(utility: Utility, source: Source, radius: float) -> FloatArray:
    """Return where |kappa|, eps_t and eps_c peak along the utility."""
    line = along_line(utility, source)
    length, feature, derivatives = line.length, line.feature, line.derivatives

    def functions(distance: FloatArray) -> FloatArray:
        return _peak_functions(derivatives(distance)[0], radius)

    # Each function's scale, as find_critical_distances sets it: the largest
    # value over the samples, or what the largest displacement U gives with
    # the feature length f, whichever is larger.
    step = CRITICAL_DISTANCE_SAMPLING * feature
    samples = np.linspace(0.0, length, max(math.ceil(length / step), 1) + 1)
    # Only given values count: a function that isn't given (NaN where the
    # source gives no horizontal movement) brackets nothing and sets no scale.
    sampled, displacement = derivatives(samples)
    size = largest_displacement(displacement)
    floor = np.array(
        [
            2 * size**2 / feature**5,
            size / feature**2 + radius * size / feature**3,
            size / feature**2 + radius * size / feature**3,
        ]
    )
    peak_functions = _peak_functions(sampled, radius)
    scales = np.maximum(
        [largest(peak_functions[:, index]) for index in range(3)], floor
    )
    return find_zeros(
        functions,
        length=length,
        step=step,
        tolerance=CRITICAL_DISTANCE_TOLERANCE,
        scales=scales,
    )


def _peak_functions(derivatives: FloatArray, radius: float) -> FloatArray:
    """Return d|kappa|^2/ds, d eps_t/ds and d eps_c/ds, shape (N, 3).

    `derivatives` is ``_derivatives``'s (N, order, direction) array, so
    eps_a = [:, 0, 0], kappa = [:, 1, 1:] and their derivatives one order up.
    """
    strain, strain_gradient = derivatives[:, 0, 0], derivatives[:, 1, 0]
    curvature, curvature_gradient = derivatives[:, 1, 1:], derivatives[:, 2, 1:]
    product = np.sum(curvature * curvature_gradient, axis=1)
    size = np.hypot(curvature[:, 0], curvature[:, 1])
    size_gradient = np.divide(product, size, out=np.zeros_like(product), where=size > 0)
    tension = np.where(strain > 0, 1.0, 0.0)
    result: FloatArray = np.stack(
        [
            2 * product,
            tension * strain_gradient + radius * size_gradient,
            (1 - tension) * strain_gradient - radius * size_gradient,
        ],
        axis=1,
    )
    return result


def _with_strains(values: pd.DataFrame, radius: float) -> pd.DataFrame:
    """Add the analytical strains to the profile's columns."""
    strain = values["along_strain"].to_numpy(dtype=np.float64)
    vertical = values["vertical_curvature"].to_numpy(dtype=np.float64)
    lateral = values["lateral_curvature"].to_numpy(dtype=np.float64)
    curvature = np.hypot(vertical, lateral)
    bending = radius * curvature
    # 1 / a subnormal curvature overflows to inf, the radius it is.
    with np.errstate(divide="ignore", over="ignore"):
        radius_of_curvature = np.where(curvature > 0, 1 / curvature, np.inf)
    radius_of_curvature[np.isnan(curvature)] = np.nan
    columns = {
        "axial_strain": strain.copy(),
        "vertical_bending_strain": radius * vertical,
        "lateral_bending_strain": radius * lateral,
        "resultant_curvature": curvature,
        "bending_strain": bending,
        "tensile_strain": np.maximum(strain, 0.0) + bending,
        "compressive_strain": np.minimum(strain, 0.0) - bending,
        "radius_of_curvature": radius_of_curvature,
    }
    units = dict(values.attrs["units"])
    result = values.assign(**columns)
    result.attrs["units"] = units | UNITS
    return result


def _with_discrete(
    values: pd.DataFrame,
    utility: Utility,
    source: Source,
    interval: float,
    radius: float,
) -> pd.DataFrame:
    """Add the discrete strains the check's docstring defines.

    The source is evaluated on the pipe's line at s +- h/2 and s +- h for
    every row s, in one call. Samples beyond an end by more than 1 um give
    NaN; those within 1 um are taken at the end. The source's flags and
    verdicts at the samples are dropped: they lie within h of a station,
    whose verdict stands.
    """
    start, end = (np.asarray(vertex, dtype=np.float64) for vertex in utility.vertices)
    length = float(np.linalg.norm(end - start))
    a, v, lat = directions(start, end)
    station = values["distance"].to_numpy(dtype=np.float64)
    offsets = np.array([-interval / 2, interval / 2, -interval, interval])
    samples = station[None, :] + offsets[:, None]
    beyond = (samples < -MERGE_TOLERANCE) | (samples > length + MERGE_TOLERANCE)
    inside = np.clip(samples[~beyond], 0.0, length)
    points = start + inside[:, None] * a
    try:
        movement = source.evaluate(x=points[:, 0], y=points[:, 1], depth=points[:, 2])
    except ValueError as error:
        raise ValueError(
            f"Utility {utility.utility_id!r}, sampling for discrete strain at an "
            f"interval of {interval:g} m: {_with_distances(str(error), inside)}"
        ) from error
    components = np.full((3, *samples.shape), np.nan)
    sampled = resolved(movement, np.stack([a, v, lat]), order=0)[:, 0, :]
    for index in range(3):
        components[index][~beyond] = sampled[:, index]
    along, vertical, lateral = components
    with np.errstate(invalid="ignore"):
        strain = (along[1] - along[0]) / interval

        def second_difference(column: str, sampled: FloatArray) -> FloatArray:
            middle = values[column].to_numpy(dtype=np.float64)
            result: FloatArray = (sampled[3] - 2 * middle + sampled[2]) / interval**2
            return result

        kappa_v = second_difference("vertical", vertical)
        kappa_l = second_difference("lateral", lateral)
        curvature = np.hypot(kappa_v, kappa_l)
        bending = radius * curvature
        with np.errstate(divide="ignore", over="ignore"):
            radius_of_curvature = np.where(curvature > 0, 1 / curvature, np.inf)
        radius_of_curvature[np.isnan(curvature)] = np.nan
        columns = {
            "discrete_axial_strain": strain,
            "discrete_vertical_curvature": kappa_v,
            "discrete_lateral_curvature": kappa_l,
            "discrete_resultant_curvature": curvature,
            "discrete_bending_strain": bending,
            "discrete_tensile_strain": np.maximum(strain, 0.0) + bending,
            "discrete_compressive_strain": np.minimum(strain, 0.0) - bending,
            "discrete_radius_of_curvature": radius_of_curvature,
        }
    units = dict(values.attrs["units"])
    result = values.assign(**columns)
    result.attrs["units"] = units | DISCRETE_UNITS
    return result


def _ends_flag(values: pd.DataFrame, interval: float, extra: str = "") -> Flag:
    """Flag the stations with no discrete curvature, a sample beyond an end.

    Found from the stations' distances, not from NaN, so stations NaN because
    the source doesn't give a value aren't counted. Curvature's reach, h,
    covers axial strain's, h/2.
    """
    distance = values["distance"].to_numpy(dtype=np.float64)
    length = float(distance[-1])
    missing = (distance - interval < -MERGE_TOLERANCE) | (
        distance + interval > length + MERGE_TOLERANCE
    )
    reason = (
        "No discrete value where a sample would fall beyond the pipe's end: "
        f"axial strain within h/2 = {interval / 2:g} m of an end, curvature "
        f"(and so discrete bending, combined strain and radius) within "
        f"h = {interval:g} m. The analytical values cover these stations."
    )
    if length < 2 * interval:
        reason += (
            f" The pipe, {length:g} m long, is shorter than 2h = {2 * interval:g} m, "
            "so no station has a discrete curvature."
        )
    if extra:
        reason += f" {extra}"
    return Flag(
        "within",
        reason,
        f"discrete samples within the pipe (interval h = {interval:g} m)",
        tuple(int(index) for index in np.flatnonzero(missing)),
    )


def _checks(values: pd.DataFrame, limits: dict[str, float]) -> pd.DataFrame:
    """Return the checks table."""
    distance = values["distance"].to_numpy(dtype=np.float64)
    rows: list[dict[str, Any]] = []
    for name, column, sign, limit_name, unit in CHECKS:
        limit = limits[limit_name]
        if not determined(values, NEEDS[name]):
            utilization, passes = check_utilization(
                math.nan, limit, smallest=sign == 0, determined=False
            )
            rows.append(
                {
                    "check": name,
                    "value": math.nan,
                    "unit": unit,
                    "limit": limit,
                    "utilization": utilization,
                    "passes": passes,
                    "governed_by": None,
                }
            )
            continue
        analytical, analytical_distance = extreme(
            values[column].to_numpy(dtype=np.float64), distance, sign
        )
        discrete, discrete_distance = extreme(
            values[f"discrete_{column}"].to_numpy(dtype=np.float64), distance, sign
        )
        value, governing_distance, governed_by, difference = governing_value(
            analytical,
            analytical_distance,
            discrete,
            discrete_distance,
            smallest=sign == 0,
        )
        utilization, passes = check_utilization(value, limit, smallest=sign == 0)
        rows.append(
            {
                "check": name,
                "value": value,
                "unit": unit,
                "limit": limit,
                "utilization": utilization,
                "governing_distance": governing_distance,
                "passes": passes,
                "governed_by": governed_by,
                "analytical": analytical,
                "analytical_distance": analytical_distance,
                "discrete": discrete,
                "discrete_distance": discrete_distance,
                "difference": difference,
            }
        )
    return checks_frame(rows)


def governing_value(
    analytical: float,
    analytical_distance: float,
    discrete: float,
    discrete_distance: float,
    *,
    smallest: bool,
) -> tuple[float, float, str, float]:
    """Return the worse of a check's two values.

    The worse is the larger in size, or the smaller for a radius
    (`smallest`). On a tie, within 1e-9, and where the discrete value is NaN
    (no station has one), the analytical value governs; where only the
    analytical value is NaN, the discrete one does.

    Returns
    -------
    value, distance : float
        The governing value and where it is.
    governed_by : {"analytical", "discrete"}
        Which governed.
    difference : float
        discrete - analytical, signed as the values are; NaN if either is.
    """
    difference = discrete - analytical
    if math.isnan(discrete):
        return analytical, analytical_distance, "analytical", difference
    if math.isnan(analytical):
        return discrete, discrete_distance, "discrete", difference
    if smallest:
        worse = discrete < analytical * (1 - TIE)
    else:
        worse = abs(discrete) > abs(analytical) * (1 + TIE)
    if worse:
        return discrete, discrete_distance, "discrete", difference
    return analytical, analytical_distance, "analytical", difference
