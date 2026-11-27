"""The source interface: what every source returns."""

from dataclasses import dataclass
from typing import Literal, Protocol

import numpy as np
import numpy.typing as npt

from garisenda._inputs import InputRecord

Verdict = Literal["within", "marginal", "outside"]
"""A validity verdict, from best to worst."""

VERDICTS: tuple[Verdict, ...] = ("within", "marginal", "outside")

PERPENDICULAR_TOLERANCE = 1e-10
"""|e.d| within which a direction e is perpendicular to a unit direction d."""

FloatArray = npt.NDArray[np.float64]


def worst(verdicts: npt.ArrayLike) -> Verdict:
    """Return the worst of some verdicts, or ``"within"`` if there are none."""
    present = set(np.asarray(verdicts, dtype=str).ravel())
    for verdict in reversed(VERDICTS):
        if verdict in present:
            return verdict
    return "within"


@dataclass(frozen=True)
class Flag:
    """Something flagged about some points of an evaluation.

    Attributes
    ----------
    verdict : {"within", "marginal", "outside"}
        The verdict it sets for its points.
    reason : str
        What is wrong and what it means for the values.
    limit : str
        The limit that set the verdict.
    points : tuple of int
        The indices of the points it applies to.
    source : str, default ""
        The name of the source in a superposition it came from, nested names
        joined by dots (``"north"``, ``"twins.north"``); empty for a lone
        source.
    """

    verdict: Verdict
    reason: str
    limit: str
    points: tuple[int, ...]
    source: str = ""


UNCHECKED_RANGE = (
    "No validity range is checked for {inputs}: the sources that would set "
    "them aren't verified yet."
)
"""The reason of a source's flag for its unchecked inputs; {inputs} names them."""
UNCHECKED_RANGE_LIMIT = "none checked yet; the sources' ranges aren't verified"
"""The limit of that flag."""


def unchecked_range_flag(inputs: tuple[str, ...], count: int) -> Flag:
    """Return the ``"within"`` flag on every point naming the unchecked inputs.

    Parameters
    ----------
    inputs : tuple of str
        One phrase per unchecked input, with the value used
        (``"k = 0.5"``), joined as "a, b or c".
    count : int
        The number of points.
    """
    names = (
        inputs[0] if len(inputs) == 1 else f"{', '.join(inputs[:-1])} or {inputs[-1]}"
    )
    return Flag(
        "within",
        UNCHECKED_RANGE.format(inputs=names),
        UNCHECKED_RANGE_LIMIT,
        tuple(range(count)),
    )


def cover_phrases(
    volume_loss: float, axis_depth: float, diameter: float
) -> tuple[str, ...]:
    """Return the phrases for an unchecked volume loss and cover z0/D."""
    return (
        f"volume loss {volume_loss * 100:.3g} %",
        f"z0/D = {axis_depth / diameter:.3g}",
    )


@dataclass(frozen=True)
class MethodRecord:
    """A method a source used: its name, equations and source.

    Attributes
    ----------
    name : str
        The method's name.
    equations : tuple of str
        The equations, as written in the docstring.
    source : str
        Its source: document, year and the equation, table or page; 🔬 while
        unverified.
    """

    name: str
    equations: tuple[str, ...]
    source: str


@dataclass(frozen=True)
class Movement:
    """Ground movement at N points, with its exact derivatives.

    Components are in the order (x, y, depth), with depth positive downward, so
    the third displacement component is settlement, positive downward. Arrays
    are plain numpy in SI; the units below are fixed.

    Attributes
    ----------
    displacement : numpy.ndarray, shape (N, 3)
        u_x, u_y and settlement, in m.
    gradient : numpy.ndarray, shape (N, 3, 3)
        ``gradient[n, i, j]`` is du_i/dx_j, dimensionless.
    hessian : numpy.ndarray, shape (N, 3, 3, 3)
        ``hessian[n, i, j, k]`` is d2u_i/dx_j dx_k, in 1/m; symmetric in j, k.
    third_derivative : numpy.ndarray, shape (N, 3, 3, 3, 3)
        ``third_derivative[n, i, j, k, l]`` is d3u_i/dx_j dx_k dx_l, in 1/m^2;
        symmetric in j, k, l. A superposition needs it to find where curvature
        peaks.
    verdict : numpy.ndarray of str, shape (N,)
        ``"within"``, ``"marginal"`` or ``"outside"`` for each point.
    flags : tuple of Flag
        Everything flagged, each with the indices of its points.
    horizontal_given : numpy.ndarray of bool, shape (N,)
        Whether the source gives the horizontal movement at each point. Where
        it doesn't, the x and y rows (``[n, 0]`` and ``[n, 1]``) of every
        array are NaN, never zero; the depth rows are given.
    horizontal_directions : numpy.ndarray, shape (K, 3)
        The unit plan directions (d_x, d_y, 0), K >= 1, along which the
        field's horizontal movement lies at points where it isn't given: a
        transverse source's lies along its tunnel's normal. Any direction
        perpendicular to all of them has no horizontal part there, so its
        component is determined by the depth rows alone (`resolved`).

    Read a component along a direction with `resolved`, which keeps what is
    determined where horizontal movement isn't given.
    """

    displacement: npt.NDArray[np.float64]
    gradient: npt.NDArray[np.float64]
    hessian: npt.NDArray[np.float64]
    third_derivative: npt.NDArray[np.float64]
    verdict: npt.NDArray[np.str_]
    flags: tuple[Flag, ...]
    horizontal_given: npt.NDArray[np.bool_]
    horizontal_directions: npt.NDArray[np.float64]

    def __post_init__(self) -> None:
        """Check that the arrays agree in shape."""
        count = self.displacement.shape[0]
        expected = {
            "displacement": (count, 3),
            "gradient": (count, 3, 3),
            "hessian": (count, 3, 3, 3),
            "third_derivative": (count, 3, 3, 3, 3),
            "verdict": (count,),
            "horizontal_given": (count,),
        }
        for name, shape in expected.items():
            actual = getattr(self, name).shape
            if actual != shape:
                raise ValueError(f"Movement.{name} has shape {actual}, not {shape}.")
        directions = self.horizontal_directions.shape
        if len(directions) != 2 or directions[0] < 1 or directions[1] != 3:
            raise ValueError(
                f"Movement.horizontal_directions has shape {directions}, not (K, 3) "
                "with K >= 1."
            )


def resolved(
    movement: Movement,
    e: FloatArray,
    along: FloatArray | None = None,
    *,
    order: int = 3,
) -> FloatArray:
    """Return the components of a movement along directions, and their derivatives.

    For each unit direction e_k and the unit direction a of a line, the
    component u.e_k and its derivatives along the line,
    d^n(u.e_k)/ds^n = e_i D^(n)_ij...l a_j ... a_l for n = 0 to `order`, with
    D^(n) the displacement, gradient, Hessian and third derivative.

    Where the movement's horizontal movement isn't given, a component is
    determined only if e_k is perpendicular to every one of its
    `horizontal_directions` d (|e_k.d| <= 1e-10): the horizontal movement
    there lies along the d's, so it adds nothing along e_k, and the component
    is e_k,z times the depth row's. Otherwise it is NaN.

    Parameters
    ----------
    movement : Movement
        The movement at N points.
    e : numpy.ndarray, shape (K, 3) or (3,)
        The directions to resolve onto, unit vectors.
    along : numpy.ndarray, shape (3,), optional
        a, the line's unit direction; needed for any order above 0.
    order : int, default 3
        The highest derivative, 0 to 3.

    Returns
    -------
    numpy.ndarray, shape (N, order + 1, K)
        ``[n, m, k]`` is d^m(u.e_k)/ds^m at point n, in m^(1 - m).
    """
    directions = np.atleast_2d(np.asarray(e, dtype=np.float64))
    if order > 0 and along is None:
        raise ValueError("resolved needs the line's direction for derivatives.")
    a = np.zeros(3) if along is None else np.asarray(along, dtype=np.float64)
    arrays = (
        movement.displacement,
        movement.gradient,
        movement.hessian,
        movement.third_derivative,
    )[: order + 1]
    contractions = (
        "ei,ni->ne",
        "ei,nij,j->ne",
        "ei,nijk,j,k->ne",
        "ei,nijkl,j,k,l->ne",
    )
    result: FloatArray = np.stack(
        [
            np.einsum(contractions[n], directions, array, *(a,) * n)
            for n, array in enumerate(arrays)
        ],
        axis=1,
    )
    missing = ~movement.horizontal_given
    if missing.any():
        crossing = np.abs(directions @ movement.horizontal_directions.T)
        determined = np.all(crossing <= PERPENDICULAR_TOLERANCE, axis=1)
        depth_contractions = ("n->n", "nj,j->n", "njk,j,k->n", "njkl,j,k,l->n")
        depth_rows = np.stack(
            [
                np.einsum(depth_contractions[n], array[missing, 2], *(a,) * n)
                for n, array in enumerate(arrays)
            ],
            axis=1,
        )
        result[missing] = np.where(
            determined, depth_rows[:, :, None] * directions[:, 2], np.nan
        )
    return result


class Source(Protocol):
    """Anything that causes ground movement.

    A source is a function of points: `evaluate` returns the movement at them,
    and the attributes carry what a result needs to be checked.
    """

    @property
    def inputs(self) -> tuple[InputRecord, ...]:
        """Every input as used."""
        ...

    @property
    def method(self) -> tuple[MethodRecord, ...]:
        """The methods used, with their equations and sources."""
        ...

    @property
    def assumptions(self) -> tuple[str, ...]:
        """What the method assumes and garisenda can't check."""
        ...

    def evaluate(self, *, x: object, y: object, depth: object) -> Movement:
        """Return the movement at points (x, y, depth)."""
        ...

    def critical_distances(
        self, *, start: object, end: object
    ) -> npt.NDArray[np.float64]:
        """Return where the source's quantities peak or change sign on a segment.

        For the straight segment from `start` to `end`, each (x, y, depth) in m,
        the distances from `start` in m, sorted and within [0, L], so a profile
        that puts stations there never misses a peak between them.
        """
        ...

    def feature_length(self, *, start: object, end: object) -> float:
        """Return the shortest length over which the field changes on a segment.

        For the straight segment from `start` to `end`, each (x, y, depth) in m,
        a length in m that a sampling interval can be tied to, such as a
        trough's width i.
        """
        ...

    def trough_extent(
        self, *, start: object, end: object, multiple: float
    ) -> tuple[float, float] | None:
        """Return where a segment is within some trough widths of the axes.

        For the straight segment from `start` to `end`, each (x, y, depth) in m,
        the distances from `start` in m of the first and last points within
        `multiple` trough widths i of any transverse trough's axis in plan, or
        None if there are none.
        """
        ...
