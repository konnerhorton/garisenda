"""How the transverse trough's width changes with depth: the width methods."""

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from garisenda._inputs import InputRecord, judgments, record

FloatArray = npt.NDArray[np.float64]

MAIR_NAME = "Mair et al. (1993), clay"
LINEAR_NAME = "linear"

MAIR_SOURCE = (
    "Mair & Taylor (1997), Theme lecture: Bored tunnelling in the urban "
    "environment, Eqs. 7-8, pp. 2361-2362, after Mair et al. (1993); the same "
    "equation as Taylor (1995), Eq. 5, p. 125 and Bracegirdle et al. (1996), "
    "Eq. 2, p. 660. Crown limit: Bracegirdle et al. (1996), p. 660."
)
LINEAR_SOURCE = (
    "The caller's choice: no source gives this width at depth. The crown limit "
    "of Bracegirdle et al. (1996), p. 660 is applied to it by garisenda."
)

MAIR_EQUATIONS = (
    "K(z) = (0.175 + 0.325 (1 - z/z0)) / (1 - z/z0)",
    "i(z) = K(z) (z0 - z) = 0.175 z0 + 0.325 (z0 - z)",
)
LINEAR_EQUATIONS = ("i(z) = k (z0 - z)",)

MAIR_ASSUMPTIONS = (
    "Mair et al. (1993)'s fit is to tunnels in clays (London Clay, soft clay, "
    "centrifuge tests); garisenda can't check the ground.",
)
LINEAR_ASSUMPTIONS = (
    "i = k (z0 - z) with the caller's k, their choice: no source gives this "
    "width at depth. With constant volume, movement is toward the axis; in "
    "sands this may underestimate horizontal movement near the edge of the "
    "trough (Mair & Taylor 1997, p. 2362).",
)


@dataclass(frozen=True)
class TroughWidth:
    """A method for the transverse trough's width at depth.

    Made by the width methods (`mair_trough_width` and the others), not
    directly. Every method gives a width linear in depth,
    i(z) = c0 z0 + c1 (z0 - z), with z the depth and z0 the tunnel's axis
    depth; the coefficients (c0, c1) may depend on the tunnel, so the method
    resolves them against its axis depth and diameter.

    Attributes
    ----------
    name : str
        The method's name, recorded as the ``trough_width`` input's value.
    resolve : callable
        ``resolve(axis_depth, diameter) -> (c0, c1)``, both dimensionless,
        with the axis depth and diameter in m: c0 z0 is the width at the axis
        depth, and the width decreases by c1 per unit of depth.
    depth_volume_ratio : float
        theta, the trough's volume below the surface as a fraction of its
        volume at the surface; 1 where the method keeps the volume constant.
    range_flags : tuple of (str, str)
        One (reason, limit) pair for each of the method's inputs outside its
        range, which the trough flags ``"outside"`` at every point.
    crown_limit_by_garisenda : bool
        Whether the crown limit is applied to this method by garisenda rather
        than stated by its source; it changes the wording of the trough's flag.
    inputs : tuple of InputRecord
        The method's own inputs.
    equations : tuple of str
        The method's equations.
    source : str
        Its citation.
    assumptions : tuple of str
        What it assumes and garisenda can't check.
    """

    name: str
    resolve: Callable[[float, float], tuple[float, float]]
    depth_volume_ratio: float
    range_flags: tuple[tuple[str, str], ...]
    crown_limit_by_garisenda: bool
    inputs: tuple[InputRecord, ...]
    equations: tuple[str, ...]
    source: str
    assumptions: tuple[str, ...]

    def coefficients(
        self, *, axis_depth: float, diameter: float
    ) -> tuple[float, float]:
        """Return (c0, c1), both dimensionless, for a tunnel.

        Parameters
        ----------
        axis_depth : float
            z0, the tunnel's axis depth in m.
        diameter : float
            D, the tunnel's diameter in m.

        Returns
        -------
        tuple of two floats
            c0 and c1 in i(z) = c0 z0 + c1 (z0 - z).
        """
        c0, c1 = self.resolve(axis_depth, diameter)
        return float(c0), float(c1)

    def at(
        self, *, depth: float | FloatArray, axis_depth: float, diameter: float
    ) -> float | FloatArray:
        """Return the trough width i, in m, at a depth.

        Computed as i = c0 z0 + c1 (z0 - z), never as K (z0 - z), so it stays
        finite as z approaches z0. No limit is applied: the trough caps depth
        at the crown before calling it.

        Parameters
        ----------
        depth : float or numpy.ndarray
            z, depth below the ground surface in m, positive downward.
        axis_depth : float
            z0, the tunnel's axis depth in m.
        diameter : float
            D, the tunnel's diameter in m.

        Returns
        -------
        float or numpy.ndarray
            i, in m.
        """
        c0, c1 = self.coefficients(axis_depth=axis_depth, diameter=diameter)
        width: float | FloatArray = c0 * axis_depth + c1 * (axis_depth - depth)
        return width


def mair_trough_width() -> TroughWidth:
    """Return Mair et al. (1993)'s trough width at depth for tunnels in clay.

    With z the depth and z0 the axis depth (Mair & Taylor 1997, Eqs. 7-8):

    - K(z) = (0.175 + 0.325 (1 - z/z0)) / (1 - z/z0), which equals Taylor's
      (1995, Eq. 5) form K = 0.325 + 0.175 / (1 - z/z0);
    - i(z) = K(z) (z0 - z) = 0.175 z0 + 0.325 (z0 - z), in m.

    At the surface K = 0.5 and i = 0.5 z0; at the crown, z0 - D/2, the width
    is 0.175 z0 + 0.1625 D. The coefficients 0.175 and 0.325 are the method,
    not inputs: they can't be swept or overridden.

    Returns
    -------
    TroughWidth
        Named ``"Mair et al. (1993), clay"``, with c0 = 0.175 and c1 = 0.325.

    Notes
    -----
    Validity: only above the tunnel crown (Bracegirdle et al. 1996, p. 660:
    "Equation 2 should only be applied when estimating ground movements above
    the level of the crown of the tunnel"); the trough flags deeper points.
    Mair et al. (1993)'s data, in Mair & Taylor (1997) Fig. 20, reach
    z/z0 of about 0.9, all in clays: for a tunnel with z0 < 5 D the crown is
    deeper than that, so near the crown the fit is extrapolated. No source
    states that as a limit, so it isn't flagged.

    Source: Mair & Taylor (1997), Theme lecture: Bored tunnelling in the urban
    environment, Eqs. 7-8, pp. 2361-2362, after Mair et al. (1993); the same
    equation in other forms in Taylor (1995), Eq. 5, p. 125 and Bracegirdle
    et al. (1996), Eq. 2, p. 660. Mair et al. (1993) itself has not been read
    yet.
    """
    return TroughWidth(
        name=MAIR_NAME,
        resolve=_mair_coefficients,
        depth_volume_ratio=1.0,
        range_flags=(),
        crown_limit_by_garisenda=False,
        inputs=(),
        equations=MAIR_EQUATIONS,
        source=MAIR_SOURCE,
        assumptions=MAIR_ASSUMPTIONS,
    )


def _mair_coefficients(axis_depth: float, diameter: float) -> tuple[float, float]:
    """Mair et al. (1993)'s (c0, c1), the same for every tunnel."""
    return 0.175, 0.325


@judgments(
    trough_width_parameter="k sets the trough width i = k (z0 - z) and depends "
    "on the ground. Pass it as a number, e.g. trough_width_parameter=0.5.",
)
def linear_trough_width(*, trough_width_parameter: object) -> TroughWidth:
    """Return a trough width linear in depth from the caller's k.

    With z the depth and z0 the axis depth: i(z) = k (z0 - z), in m. At the
    surface it is k z0, the width of `transverse_surface_trough` with the
    same k; it reaches zero at the axis.

    Parameters
    ----------
    trough_width_parameter : float
        k, dimensionless. A design judgment with no default, recorded as the
        caller's choice: no source gives this width at depth. Must be positive
        and finite.

    Returns
    -------
    TroughWidth
        Named ``"linear"``, with c0 = 0 and c1 = k, and the
        ``trough_width_parameter`` input record.

    Raises
    ------
    TypeError
        If `trough_width_parameter` is missing.
    ValueError
        If it isn't positive and finite.

    Notes
    -----
    Validity: only above the tunnel crown, the limit Bracegirdle et al.
    (1996), p. 660 give for Mair et al. (1993)'s width, applied to this method
    by garisenda; the trough flags deeper points. No range is checked for k.

    Source: the caller's choice; no source gives this width at depth.
    """
    k, k_record = record(
        "trough_width_parameter",
        trough_width_parameter,
        kind="design judgment",
        unit="dimensionless",
        plain_number="read as SI",
    )
    k = float(k)
    if not (math.isfinite(k) and k > 0):
        raise ValueError(f"trough_width_parameter must be positive, not {k}.")
    return TroughWidth(
        name=LINEAR_NAME,
        resolve=lambda axis_depth, diameter: (0.0, k),
        depth_volume_ratio=1.0,
        range_flags=(),
        crown_limit_by_garisenda=True,
        inputs=(k_record,),
        equations=LINEAR_EQUATIONS,
        source=LINEAR_SOURCE,
        assumptions=LINEAR_ASSUMPTIONS,
    )
