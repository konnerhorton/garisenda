"""Where a Gaussian trough's horizontal movement comes from: the methods."""

from dataclasses import dataclass, replace

import numpy as np

from garisenda._inputs import InputRecord, Sourced, record_method
from garisenda.sources._movement import Flag, MethodRecord, Movement

CONSTANT_VOLUME_NAME = "constant volume (Taylor 1995)"
TOWARD_AXIS_NAME = "toward the axis (O'Reilly & New 1982)"

CONSTANT_VOLUME_SOURCE = (
    "Taylor (1995), Tunnelling in soft ground in the UK, p. 125; Mair & Taylor "
    "(1997), Theme lecture: Bored tunnelling in the urban environment, p. 2362."
)
TOWARD_AXIS_SOURCE = (
    "🔬 O'Reilly & New (1982), horizontal movement toward the axis. Not verified "
    "against the source yet."
)


@dataclass(frozen=True)
class HorizontalMovement:
    """A method for a Gaussian trough's horizontal movement.

    Made by `constant_volume` and `toward_axis`, not directly. The
    settlement trough alone doesn't give the horizontal movement: each method
    adds an assumption about how the ground moves, and each trough accepts the
    methods that apply to it. The movement lies along the tunnel's right-hand
    normal n, as u_n; nothing moves along the tunnel.

    Attributes
    ----------
    name : str
        The method's name, recorded as the ``horizontal_movement`` input's
        value.
    equations : tuple of str
        The method's equations.
    source : str
        Its citation.
    assumptions : tuple of str
        What it assumes and garisenda can't check.
    """

    name: str
    equations: tuple[str, ...]
    source: str
    assumptions: tuple[str, ...]


def constant_volume() -> HorizontalMovement:
    """Return horizontal movement from constant volume, for the trough at depth.

    With S(o, z) the settlement at offset o and depth z, the ground's volume
    is constant (undrained) where du_n/do + dS/dz = 0. For the trough at depth
    with width i(z) = c0 z0 + c1 (z0 - z) and r = o / i, the one solution that
    is zero over the axis is u_n = -c1 r S, in m, along the right-hand normal
    n. Its vectors meet the centerline (c0 / c1) z0 below the axis: for Mair
    et al. (1993)'s width, 0.175 z0 / 0.325 below it, the point Taylor (1995)
    gives, which is 65 % of the movement toward the axis at the surface (Mair
    & Taylor 1997).

    For `gs.sources.transverse_trough` only: it needs the trough's change with
    depth, which the surface trough doesn't have.

    Returns
    -------
    HorizontalMovement
        Named ``"constant volume (Taylor 1995)"``.

    Notes
    -----
    Validity: as the trough's. In sands, movement toward a point on the
    centerline may underestimate horizontal movement near the edge of the
    trough (Mair & Taylor 1997, p. 2362); garisenda can't check the ground.
    With Oteo et al. (2003)'s widths, which give no horizontal movement, it is
    garisenda's derivation, and the trough's records say so.

    Source: Taylor (1995), Tunnelling in soft ground in the UK, p. 125, the
    point toward which the ground moves under constant volume; Mair & Taylor
    (1997), Theme lecture: Bored tunnelling in the urban environment, p. 2362.
    """
    return HorizontalMovement(
        name=CONSTANT_VOLUME_NAME,
        equations=(
            "du_n/do + dS/dz = 0 (constant volume)",
            "u_n(o, z) = -c1 r S",
        ),
        source=CONSTANT_VOLUME_SOURCE,
        assumptions=(
            "Constant volume (undrained) below the surface, where the trough's "
            "volume doesn't change with depth, which sets the horizontal movement.",
        ),
    )


def toward_axis() -> HorizontalMovement:
    """Return horizontal movement toward the tunnel axis, for the surface trough.

    With S(o) the settlement at offset o and z0 the axis depth, each point
    moves toward the axis, so its horizontal movement is h(o) = (o / z0) S(o),
    and the displacement along the right-hand normal n is u_n = -(o / z0) S,
    in m.

    For `gs.sources.transverse_surface_trough` only.

    Returns
    -------
    HorizontalMovement
        Named ``"toward the axis (O'Reilly & New 1982)"``.

    Notes
    -----
    Validity: as the trough's. In sands, movement toward the axis may
    underestimate horizontal movement near the edge of the trough (Mair &
    Taylor 1997, p. 2362); garisenda can't check the ground.

    Source: 🔬 O'Reilly & New (1982), horizontal movement toward the axis. Not
    verified against the source yet.
    """
    return HorizontalMovement(
        name=TOWARD_AXIS_NAME,
        equations=("u_n(o) = -(o / z0) S(o)",),
        source=TOWARD_AXIS_SOURCE,
        assumptions=(
            "Ground moves toward the tunnel axis, which sets horizontal movement.",
        ),
    )


NOT_GIVEN = (
    "Horizontal movement not given (horizontal_movement=None): the trough gives "
    "settlement only; profile values that depend on it are NaN, and checks that "
    "need them are not determined."
)
NOT_GIVEN_LIMIT = "a horizontal movement method"
NOT_GIVEN_ASSUMPTION = (
    "Horizontal movement isn't given (horizontal_movement=None): only settlement "
    "is computed, and nothing is assumed about how the ground moves horizontally."
)
NONE_HOW = (
    " Or write horizontal_movement=None for none: settlement only, and the "
    "checks that need horizontal movement aren't determined."
)


def read_horizontal_movement(
    value: object,
    *,
    function: str,
    accepted: tuple[str, ...],
    how: str,
    why: dict[str, str] | None = None,
) -> tuple[HorizontalMovement | None, InputRecord]:
    """Record a trough's horizontal movement method, or raise `TypeError`.

    `accepted` names the methods `function` takes; another method is refused
    with its reason in `why`, if there is one, and `how`. None, plain or in
    a `Sourced`, is no horizontal movement, recorded as ``"none"``.
    """
    unwrapped = value.value if isinstance(value, Sourced) else value
    if unwrapped is None:
        source = value.source if isinstance(value, Sourced) else None
        return None, InputRecord(
            "horizontal_movement", "none", "design judgment", "none", source
        )
    method, entry = record_method(
        "horizontal_movement",
        value,
        kind="design judgment",
        expected=HorizontalMovement,
        how=how,
    )
    if method.name not in accepted:
        reason = (why or {}).get(method.name)
        reason = f": {reason}" if reason else "."
        raise TypeError(
            f"{function} doesn't take the horizontal movement method "
            f"{method.name!r}{reason} {how}"
        )
    return method, entry


def horizontal_records(
    method: HorizontalMovement | None,
    *,
    source_note: str = "",
    assumptions: tuple[str, ...] = (),
) -> tuple[tuple[MethodRecord, ...], tuple[str, ...]]:
    """Return a trough's horizontal movement method record and assumptions.

    With no method, there is no record, and one assumption says so.
    `source_note` and `assumptions` are added to a method's own.
    """
    if method is None:
        return (), (NOT_GIVEN_ASSUMPTION,)
    record = MethodRecord(
        f"Horizontal movement, {method.name}",
        method.equations,
        method.source + source_note,
    )
    return (record,), (*method.assumptions, *assumptions)


def without_horizontal(movement: Movement) -> Movement:
    """Return a movement with its horizontal movement not given, flagged.

    The x and y rows of every array are NaN and `horizontal_given` is False
    at every point; the depth rows, the verdicts and the directions are kept.
    One ``"within"`` flag covers every point: it isn't a validity limit.
    """
    arrays = []
    for array in (
        movement.displacement,
        movement.gradient,
        movement.hessian,
        movement.third_derivative,
    ):
        kept = array.copy()
        kept[:, :2] = np.nan
        arrays.append(kept)
    count = movement.displacement.shape[0]
    flag = Flag("within", NOT_GIVEN, NOT_GIVEN_LIMIT, tuple(range(count)))
    return replace(
        movement,
        displacement=arrays[0],
        gradient=arrays[1],
        hessian=arrays[2],
        third_derivative=arrays[3],
        flags=(*movement.flags, flag),
        horizontal_given=np.zeros(count, dtype=bool),
    )
