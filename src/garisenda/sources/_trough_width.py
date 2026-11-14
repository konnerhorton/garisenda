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


OTEO_NAME = "Oteo et al. (2003), i0 = k z0"
OTEO_SAGASETA_NAME = "Oteo et al. (2003), i0 after Sagaseta & Oteo (1974)"

OTEO_SOURCE = (
    "Oteo Mazo, Rodríguez Ortiz & Mendaña Saavedra (2003), Sobre los sistemas "
    "y parámetros geotécnicos de diseño en la ampliación del metro de Madrid, "
    "Revista de Obras Públicas 3429: the trough at depth, Fig. 13, p. 61; "
    "i0 = alpha z0, p. 59. Reprinted by Díez Rubio & Oteo Mazo (2014), "
    "Revista de Obras Públicas 3557, Fig. 10, p. 62. Horizontal movement: "
    "garisenda's, from constant volume (Taylor 1995, p. 125); the source gives "
    "none. Crown limit: Bracegirdle et al. (1996), p. 660, applied by garisenda."
)
OTEO_SAGASETA_SOURCE = (
    "Oteo Mazo, Rodríguez Ortiz & Mendaña Saavedra (2003), Sobre los sistemas "
    "y parámetros geotécnicos de diseño en la ampliación del metro de Madrid, "
    "Revista de Obras Públicas 3429: the trough at depth, Fig. 13, p. 61. "
    "Surface width after Sagaseta & Oteo (1974), as restated by Oteo et al. "
    "(2003), p. 59 and Díez Rubio & Oteo Mazo (2014), Revista de Obras "
    "Públicas 3557, p. 61. Horizontal movement: garisenda's, from constant "
    "volume (Taylor 1995, p. 125); the source gives none. Crown limit: "
    "Bracegirdle et al. (1996), p. 660, applied by garisenda."
)

OTEO_DEPTH_EQUATIONS = (
    "z_i = z0 + D/2",
    "i(z) = i0 (1 - 2 z / (2 z0 + D)) = i0 (z_i - z) / z_i",
    "c0 = i0 D / (2 z0 z_i), c1 = i0 / z_i",
    "S(o, z) = theta(z) (Q / i) exp(-r^2 / 2), theta(z) = 1 at the surface, "
    "theta below it",
)
OTEO_EQUATIONS = ("i0 = k z0", *OTEO_DEPTH_EQUATIONS)
OTEO_SAGASETA_EQUATIONS = ("i0 = eta D (0.52 z0 / D - 0.21)", *OTEO_DEPTH_EQUATIONS)

OTEO_ASSUMPTIONS = (
    "Oteo et al. (2003)'s method was developed for Madrid's ground (their "
    "section 4); garisenda can't check the ground.",
    "theta's choice isn't explained by the source, which gives only its range, "
    "0.8-1.0.",
    "theta = 1 at the surface (within 1 mm of it) and the caller's theta at "
    "every depth below it, a step at the surface: garisenda's reading of "
    "V_s,z = theta V_s,0, the volume at depth as a fraction of the volume at "
    "the surface. Fig. 13 as printed would scale the surface trough by theta "
    "too.",
    "sqrt(2 pi) where Oteo et al. (2003) print its rounded value 2.5, in "
    "V_s = 2.5 i delta_max, so the surface trough is the same Gaussian as "
    "every method's.",
    "Horizontal movement is garisenda's: constant volume (Taylor 1995) applied "
    "to Oteo et al. (2003)'s settlement at depth, which gives none. Its vectors "
    "point at the invert, D/2 below the axis; in sands, movement toward a point "
    "on the centerline may underestimate horizontal movement near the edge of "
    "the trough (Mair & Taylor 1997, p. 2362).",
)
OTEO_K_ASSUMPTIONS = (
    "No validity range is checked for k: Oteo et al. (2003) give alpha of the "
    "order of 0.5-0.6 from Madrid measurements (p. 59), not a stated range.",
)
OTEO_SAGASETA_ASSUMPTIONS = (
    "Sagaseta & Oteo (1974)'s surface width is for homogeneous ground without "
    "considerable influence of the fill (H_p <= 1-1.5 D; Oteo et al. 2003, "
    "p. 59), which garisenda can't check without the ground profile.",
)

THETA_RANGE = (0.8, 1.0)
"""theta's range, Oteo et al. (2003), Fig. 13."""
ETA_RANGE = (0.75, 1.25)
"""eta's range, Oteo et al. (2003), p. 59; Díez Rubio & Oteo (2014), p. 61."""

DEPTH_VOLUME_RATIO = (
    "theta, the trough's volume below the surface as a fraction of its volume "
    "at the surface, is a correction coefficient the source gives as 0.8-1.0 "
    "without saying how to choose it. Pass it as a number, e.g. "
    "depth_volume_ratio=0.9."
)


def _positive(name: str, value: object) -> tuple[float, InputRecord]:
    """Record a dimensionless design judgment that must be positive and finite."""
    magnitude, entry = record(
        name,
        value,
        kind="design judgment",
        unit="dimensionless",
        plain_number="read as SI",
    )
    number = float(magnitude)
    if not (math.isfinite(number) and number > 0):
        raise ValueError(f"{name} must be positive and finite, not {number}.")
    return number, entry


def _range_flag(
    name: str, value: float, limits: tuple[float, float], source: str
) -> tuple[tuple[str, str], ...]:
    """Return a (reason, limit) range flag if `value` is outside `limits`."""
    low, high = limits
    if low <= value <= high:
        return ()
    return (
        (
            f"{name} = {value:.6g} is outside the range {source} give for it; "
            "the trough there is extrapolated.",
            f"{low:g} <= {name} <= {high:g}",
        ),
    )


def _theta_flags(theta: float) -> tuple[tuple[str, str], ...]:
    return _range_flag(
        "depth_volume_ratio", theta, THETA_RANGE, "Oteo et al. (2003), Fig. 13,"
    )


def _oteo_coefficients(
    surface_width: Callable[[float, float], float],
) -> Callable[[float, float], tuple[float, float]]:
    """Return Oteo et al. (2003)'s resolve, from i0(z0, D)."""

    def resolve(axis_depth: float, diameter: float) -> tuple[float, float]:
        i0 = surface_width(axis_depth, diameter)
        invert = axis_depth + diameter / 2
        return i0 * diameter / (2 * axis_depth * invert), i0 / invert

    return resolve


@judgments(
    trough_width_parameter="k sets the surface trough width i0 = k z0 and "
    "depends on the ground. Pass it as a number, e.g. "
    "trough_width_parameter=0.5.",
    depth_volume_ratio=DEPTH_VOLUME_RATIO,
)
def oteo_trough_width(
    *, trough_width_parameter: object, depth_volume_ratio: object
) -> TroughWidth:
    """Return Oteo et al. (2003)'s trough width at depth, from the caller's k.

    With z the depth, z0 the axis depth, D the diameter and z_i = z0 + D/2
    the invert's depth (Oteo et al. 2003, Fig. 13, p. 61, with H = z0):

    - surface width: i0 = k z0, in m, Oteo et al. (2003)'s alternative
      i = alpha H (p. 59), with k their alpha;
    - width at depth: i(z) = i0 (1 - 2 z / (2 z0 + D)) = i0 (z_i - z) / z_i,
      in m, which reaches zero at the invert; as c0 z0 + c1 (z0 - z),
      c0 = i0 D / (2 z0 z_i) and c1 = i0 / z_i;
    - settlement: the Gaussian trough with volume V_L A at the surface and
      theta V_L A below it, so the greatest settlement at depth is
      delta_z,max = theta delta_0,max i0 / i_z, the paper's
      delta_0,max (2H + D) / (2H + D - 2z) theta.

    Parameters
    ----------
    trough_width_parameter : float
        k, dimensionless: Oteo et al. (2003)'s alpha in i = alpha H, of the
        order of 0.5-0.6 from Madrid measurements (p. 59). A design judgment
        with no default. Must be positive and finite. No range is checked.
    depth_volume_ratio : float
        theta, dimensionless: the trough's volume below the surface as a
        fraction of its volume at the surface, V_s,z = theta V_s,0, a
        "correction coefficient" of 0.8-1.0 (Fig. 13). A design judgment with
        no default, given as a plain ratio, not in percent. Must be positive
        and finite.

    Returns
    -------
    TroughWidth
        Named ``"Oteo et al. (2003), i0 = k z0"``, with its two inputs
        recorded.

    Raises
    ------
    TypeError
        If a judgment is missing.
    ValueError
        If one isn't positive and finite.

    Notes
    -----
    theta = 1 at the surface, within 1 mm of it, so the surface trough is
    `transverse_surface_trough`'s settlement with the same k; below it the
    caller's theta applies at every depth, a step at the surface. Fig. 13 as
    printed applies theta at z = 0 too, which would scale the surface trough;
    garisenda reads theta as the ratio of the volume at depth to the volume
    at the surface, V_s,z = theta V_s,0, which is 1 there by definition.
    The paper's V_s = 2.5 i delta_max is the Gaussian's volume with sqrt(2 pi)
    rounded; garisenda uses sqrt(2 pi).

    Horizontal movement is garisenda's, not the paper's, which gives none:
    constant volume (Taylor 1995, p. 125) holds below the surface, where the
    volume theta V_L A doesn't change with depth, and gives
    u_n = -o S / (z_i - z), toward the invert. At the surface it is z0 / z_i
    of `transverse_surface_trough`'s, which points at the axis; across the
    step it is 1 / theta of the value just below, as settlement is.

    Validity: no limit in depth is stated; garisenda applies Bracegirdle et
    al. (1996, p. 660)'s crown limit, and the trough flags deeper points.
    theta outside 0.8-1.0 is flagged ``"outside"`` at every point. No range
    is checked for k. The method was developed for Madrid's ground.

    Source: Oteo Mazo, Rodríguez Ortiz & Mendaña Saavedra (2003), Revista de
    Obras Públicas 3429, Fig. 13, p. 61 and p. 59; reprinted by Díez Rubio &
    Oteo Mazo (2014), Revista de Obras Públicas 3557, Fig. 10, p. 62.
    """
    k, k_record = _positive("trough_width_parameter", trough_width_parameter)
    theta, theta_record = _positive("depth_volume_ratio", depth_volume_ratio)
    return TroughWidth(
        name=OTEO_NAME,
        resolve=_oteo_coefficients(lambda axis_depth, diameter: k * axis_depth),
        depth_volume_ratio=theta,
        range_flags=_theta_flags(theta),
        crown_limit_by_garisenda=True,
        inputs=(k_record, theta_record),
        equations=OTEO_EQUATIONS,
        source=OTEO_SOURCE,
        assumptions=(*OTEO_ASSUMPTIONS, *OTEO_K_ASSUMPTIONS),
    )


@judgments(
    ground_parameter="eta sets the surface trough width "
    "i0 = eta D (0.52 z0 / D - 0.21) and depends on the ground. Pass it as a "
    "number, e.g. ground_parameter=1.0.",
    depth_volume_ratio=DEPTH_VOLUME_RATIO,
)
def oteo_sagaseta_trough_width(
    *, ground_parameter: object, depth_volume_ratio: object
) -> TroughWidth:
    """Return Oteo et al. (2003)'s trough width at depth, i0 after Sagaseta & Oteo.

    As `oteo_trough_width`, with the surface width of Sagaseta & Oteo (1974),
    as restated by Oteo et al. (2003, p. 59) and Díez Rubio & Oteo (2014,
    p. 61), with H = z0 the axis depth:

    - surface width: i0 = eta D (0.52 z0 / D - 0.21), in m, positive for
      every buried tunnel (z0 / D > 0.404);
    - width at depth: i(z) = i0 (z_i - z) / z_i, z_i = z0 + D/2, so
      c0 = i0 D / (2 z0 z_i) and c1 = i0 / z_i (Oteo et al. 2003, Fig. 13);
    - settlement: volume V_L A at the surface and theta V_L A below it.

    Parameters
    ----------
    ground_parameter : float
        eta, dimensionless: 0.75-1.25 (Oteo et al. 2003, p. 59), from 0.75 in
        Madrid's Quaternary ground to 1.25 in its peñuelas and gypsum (Díez
        Rubio & Oteo 2014, p. 61). A design judgment with no default. Must be
        positive and finite.
    depth_volume_ratio : float
        theta, dimensionless, as for `oteo_trough_width`: 0.8-1.0 (Fig. 13),
        a plain ratio. A design judgment with no default. Must be positive
        and finite.

    Returns
    -------
    TroughWidth
        Named ``"Oteo et al. (2003), i0 after Sagaseta & Oteo (1974)"``, with
        its two inputs recorded.

    Raises
    ------
    TypeError
        If a judgment is missing.
    ValueError
        If one isn't positive and finite.

    Notes
    -----
    theta at the surface, the step below it, sqrt(2 pi) for 2.5 and the
    horizontal movement are as for `oteo_trough_width`.

    Validity: garisenda applies Bracegirdle et al. (1996, p. 660)'s crown
    limit, and the trough flags deeper points. eta outside 0.75-1.25 and
    theta outside 0.8-1.0 are flagged ``"outside"`` at every point. The
    surface width is for homogeneous ground without considerable influence
    of the fill, H_p <= 1-1.5 D (Oteo et al. 2003, p. 59), which garisenda
    can't check; the method was developed for Madrid's ground.

    Source: Oteo Mazo, Rodríguez Ortiz & Mendaña Saavedra (2003), Revista de
    Obras Públicas 3429, Fig. 13, p. 61 and p. 59; Díez Rubio & Oteo Mazo
    (2014), Revista de Obras Públicas 3557, p. 61; after Sagaseta & Oteo
    (1974), not yet read.
    """
    eta, eta_record = _positive("ground_parameter", ground_parameter)
    theta, theta_record = _positive("depth_volume_ratio", depth_volume_ratio)
    return TroughWidth(
        name=OTEO_SAGASETA_NAME,
        resolve=_oteo_coefficients(
            lambda axis_depth, diameter: (
                eta * diameter * (0.52 * axis_depth / diameter - 0.21)
            )
        ),
        depth_volume_ratio=theta,
        range_flags=(
            *_range_flag(
                "ground_parameter",
                eta,
                ETA_RANGE,
                "Oteo et al. (2003), p. 59 and Díez Rubio & Oteo (2014), p. 61,",
            ),
            *_theta_flags(theta),
        ),
        crown_limit_by_garisenda=True,
        inputs=(eta_record, theta_record),
        equations=OTEO_SAGASETA_EQUATIONS,
        source=OTEO_SAGASETA_SOURCE,
        assumptions=(*OTEO_ASSUMPTIONS, *OTEO_SAGASETA_ASSUMPTIONS),
    )
