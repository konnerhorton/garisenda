"""Helpers the asset checks share: reading inputs, the line along an asset, extremes."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd

from garisenda._asset import Asset, asset_name
from garisenda._inputs import InputRecord, Sourced, record
from garisenda._result import Result
from garisenda._units import PlainNumber
from garisenda.buildings._building import Building
from garisenda.profile._movement_profile import MERGE_TOLERANCE, merge_stations
from garisenda.sources._critical import _with_distances
from garisenda.sources._movement import Source, resolved
from garisenda.sources._segment import directions
from garisenda.utilities._utility import Utility

FloatArray = npt.NDArray[np.float64]

TIE = 1e-9
"""Relative difference within which two extremes are equal (as `Result.governing`)."""


INTERACTIONS = ("greenfield",)
"""The soil-structure interactions Phase 1 takes."""


def read_profile[A: (Utility, Building)](
    profile: object, check: str, asset_type: type[A]
) -> tuple[A, Source]:
    """Return a movement profile's asset and source, or raise `TypeError`.

    The profile must run along an `asset_type`: a utility for the pipe
    checks, a building for `check_building`.
    """
    if (
        isinstance(profile, Result)
        and profile.analysis == "movement_profile"
        and isinstance(profile.asset, asset_type)
        and profile.source is not None
    ):
        return profile.asset, profile.source
    if isinstance(profile, Result):
        what = f"a Result of {profile.analysis!r}"
        if profile.asset is not None:
            label, asset_id, _ = asset_name(profile.asset)
            what += f" along {label.lower()} {asset_id!r}"
    else:
        what = type(profile).__name__
    noun = asset_type.__name__.lower()
    raise TypeError(
        f"{check} needs a movement profile along a {noun}, the Result of "
        f"gs.movement_profile({noun}, source, spacing=...), not {what}."
    )


def read_interaction(interaction: object, asset: str = "pipe") -> InputRecord:
    source = None
    if isinstance(interaction, Sourced):
        source = interaction.source
        interaction = interaction.value
    if interaction not in INTERACTIONS:
        raise ValueError(
            f'interaction must be "greenfield", not {interaction!r}: Phase 1 '
            f"assesses the {asset} as following the ground."
        )
    return InputRecord("interaction", "greenfield", "design judgment", "name", source)


def read_limits(**given: object) -> tuple[dict[str, float], list[InputRecord]]:
    """Return the strain and radius limits in SI (NaN for none) and their records."""
    limits: dict[str, float] = {}
    records: list[InputRecord] = []
    for name, value in given.items():
        limits[name], entry = read_limit(name, value)
        records.append(entry)
    return limits, records


def interval_assumption(interval: float, what: str) -> str:
    """Return the assumption sentence for discrete strain over `what`."""
    return (
        f"Discrete strain is computed over {what}, "
        "centered on each station: axial strain from the movements at s +- h/2, "
        "curvature in each plane from s - h, s and s + h (the second "
        "difference), with the same small-slope approximation as the "
        "analytical values. Stations closer to an end than that have none."
    )


def unlimited_assumption(limits: dict[str, float]) -> list[str]:
    """Return the assumption naming the checks with no limit, if any."""
    unlimited = [name for name, limit in limits.items() if math.isnan(limit)]
    if not unlimited:
        return []
    return [
        f"No limit was given for {', '.join(unlimited)}: those checks are "
        "reported without a utilization."
    ]


def read_limit(
    name: str,
    value: object,
    *,
    unit: str | None = None,
    plain_number: PlainNumber | None = None,
) -> tuple[float, InputRecord]:
    """Return a limit in SI (NaN for none) and its input record.

    The unit is m, a plain number read as SI, for the radius limit, and
    dimensionless, a plain number refused, for a strain limit, unless given.
    """
    source = None
    unwrapped = value.value if isinstance(value, Sourced) else value
    if unwrapped is None:
        if isinstance(value, Sourced):
            source = value.source
        return math.nan, InputRecord(name, "none", "design judgment", "none", source)
    is_radius = name == "radius_of_curvature_limit"
    magnitude, entry = record(
        name,
        value,
        kind="design judgment",
        unit=unit or ("m" if is_radius else "dimensionless"),
        plain_number=plain_number or ("read as SI" if is_radius else "refuse"),
    )
    limit = float(magnitude)
    if not (math.isfinite(limit) and limit >= 0):
        raise ValueError(
            f"{name} must be zero or positive, or None for no limit, not {limit}."
        )
    return limit, entry


@dataclass(frozen=True)
class Along:
    """A straight utility's line, with the source's derivatives along it.

    `derivatives(distance)` returns ``_derivatives``'s (N, order, direction)
    array (direction along, vertical, lateral) and the (N, 3) displacements,
    at the given distances along the utility. `directions` are the unit
    vectors along, vertical and lateral, to project the displacements onto.
    """

    length: float
    feature: float
    derivatives: Callable[[FloatArray], tuple[FloatArray, FloatArray]]
    directions: tuple[FloatArray, FloatArray, FloatArray]


def along_line(asset: Asset, source: Source) -> Along:
    """Return the asset's line and the source's derivatives along it."""
    start, end = (np.asarray(vertex, dtype=np.float64) for vertex in asset.vertices)
    length = float(np.linalg.norm(end - start))
    a, v, lat = directions(start, end)
    feature = float(source.feature_length(start=start, end=end))
    label, asset_id, _ = asset_name(asset)
    where = f"{label} {asset_id!r}"

    def derivatives(distance: FloatArray) -> tuple[FloatArray, FloatArray]:
        points = start + distance[:, None] * a
        try:
            movement = source.evaluate(
                x=points[:, 0], y=points[:, 1], depth=points[:, 2]
            )
        except ValueError as error:
            raise ValueError(
                f"{where}: {_with_distances(str(error), distance)}"
            ) from error
        components = resolved(movement, np.stack([a, v, lat]), a)
        return components[:, 1:, :], components[:, 0, :]

    return Along(length, feature, derivatives, (a, v, lat))


def add_stations(
    distance: FloatArray, is_critical: npt.NDArray[np.bool_], peaks: FloatArray
) -> tuple[FloatArray, npt.NDArray[np.bool_]]:
    """Add the peaks to the profile's stations, marked critical.

    A peak within 1 um of a station marks that station critical and leaves its
    distance as it is, so the profile's own rows are unchanged.
    """
    critical = is_critical.copy()
    new: list[float] = []
    for peak in peaks.tolist():
        nearest = int(np.argmin(np.abs(distance - peak)))
        if abs(distance[nearest] - peak) < MERGE_TOLERANCE:
            critical[nearest] = True
        else:
            new.append(peak)
    return merge_stations(
        np.concatenate([distance, new]),
        np.concatenate([critical, np.ones(len(new), dtype=bool)]),
    )


def extreme(values: FloatArray, distance: FloatArray, sign: int) -> tuple[float, float]:
    """Return a column's extreme and its distance, or NaN and NaN if none.

    `sign` +1 is the largest positive value, -1 the most negative and 0 the
    smallest finite value above zero (a radius). Equal extremes, within 1e-9
    of the extreme's size, go to the smallest distance.
    """
    if sign == 0:
        found = np.isfinite(values) & (values > 0)
        if not found.any():
            return math.nan, math.nan
        target = float(np.min(values[found]))
        tied = found & (values <= target * (1 + TIE))
    else:
        signed = sign * values
        found = np.isfinite(signed) & (signed > 0)
        if not found.any():
            return math.nan, math.nan
        target = float(np.max(signed[found]))
        tied = found & (signed >= target * (1 - TIE))
    index = int(np.flatnonzero(tied)[np.argmin(distance[tied])])
    return float(values[index]), float(distance[index])


def check_utilization(
    value: float, limit: float, *, smallest: bool, determined: bool = True
) -> tuple[float, Any]:
    """Return a check's utilization and whether it passes.

    Utilization is |value| / limit, or limit / value for a radius
    (`smallest`). A zero limit allows nothing: a nonzero
    value has utilization infinity and fails, a zero value has 0 and passes,
    and a zero radius limit gives 0 and passes. A check that couldn't be
    determined (no position along the pipe has a value)
    has NaN and NA even with a limit: not determined is never a pass.
    """
    if math.isnan(limit) or not determined:
        return math.nan, pd.NA
    if math.isnan(value):
        return math.nan, True
    if smallest:
        utilization = limit / value
    elif limit == 0:
        utilization = math.inf if value != 0 else 0.0
    else:
        utilization = abs(value) / limit
    return utilization, bool(utilization <= 1)
