"""Loganathan & Poulos (1998)'s closed-form ground movements in clay."""

import dataclasses
import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from garisenda._inputs import InputRecord, judgments, preset_caveats, record
from garisenda.sources._critical import find_critical_distances
from garisenda.sources._movement import Flag, MethodRecord, Movement
from garisenda.sources._section import SectionDerivatives, section_tensors
from garisenda.sources._segment import (
    check_outside_bore,
    offset_extent,
    read_multiple,
    read_points,
    read_segment,
)
from garisenda.sources._tunnel import IdealizedTunnel

DEPTH_TOLERANCE = 1e-3
"""Depth in m above the surface within which a point counts as at it."""
CRITICAL_DISTANCE_SAMPLING = 1 / 8
"""Sampling interval for critical distances, as a fraction of the feature length."""
CRITICAL_DISTANCE_TOLERANCE = 1e-9
"""Length in m to which critical distances are found."""

# Eq. 6's decay constants, as printed: ln 4 and ln 2, rounded.
SURFACE_DECAY = 1.38
DEPTH_DECAY = 0.69
# Eq. 9: i / R = 1.15 (H / 2R)^0.9.
WIDTH_FACTOR = 1.15
WIDTH_EXPONENT = 0.9

# The (a, b) orders of d^(a+b) / do^a dz^b the source interface needs.
ORDERS = tuple((a, n - a) for n in range(4) for a in range(n, -1, -1))

# The polynomials p_j(t; c) with d^j/dt^j exp(-c t^2) = p_j(t; c) exp(-c t^2),
# for j <= 3, each as (coefficient, power of c, power of t) terms.
EXPONENTIAL_POLYNOMIALS: dict[int, tuple[tuple[float, int, int], ...]] = {
    0: ((1.0, 0, 0),),
    1: ((-2.0, 1, 1),),
    2: ((4.0, 2, 2), (-2.0, 1, 0)),
    3: ((-8.0, 3, 3), (12.0, 2, 1)),
}

# Past this argument e^(x^2) erfc(x) overflows in e^(x^2); its asymptotic
# series to four terms is then accurate to about 1e-11 relative.
ERFCX_ASYMPTOTIC = 25.0

EQUATIONS = (
    "kappa = 3 - 4 nu",
    "L = H cot(beta) + R",
    "E = exp(-1.38 x^2 / L^2 - 0.69 z^2 / H^2)",
    "S(x, z) = eps0 R^2 E [-(z - H) / (x^2 + (z - H)^2) "
    "+ kappa (z + H) / (x^2 + (z + H)^2) "
    "- 2 z (x^2 - (z + H)^2) / (x^2 + (z + H)^2)^2]",
    "U_x(x, z) = -eps0 R^2 E x [1 / (x^2 + (H - z)^2) "
    "+ kappa / (x^2 + (H + z)^2) - 4 z (z + H) / (x^2 + (H + z)^2)^2]",
    "i = 1.15 R (H / 2R)^0.9 L / (H + R)",
)

SOURCES = (
    "Loganathan & Poulos (1998), Analytical prediction for tunneling-induced "
    "ground movements in clays, J. Geotech. Geoenviron. Eng. 124(9): "
    "settlement at depth, Eq. 10, p. 850; horizontal movement, Eq. 12, "
    "p. 850; the nonuniform ground loss, Eq. 6 and Fig. 4, pp. 848-849; the "
    "surface trough width, Eq. 9, p. 849."
)

ASSUMPTIONS = (
    "Clay, undrained and short term, with the tunnel's ovalization neglected "
    "(Loganathan & Poulos 1998, p. 849).",
    "The method is less satisfactory for layered and sandy ground than for "
    "uniform clay (Loganathan & Poulos 1998, p. 854).",
    "The equivalent ground loss eps0 is a ground loss at the tunnel, not the "
    "surface volume loss of a Gaussian trough. Loganathan & Poulos (1998) "
    "estimate it from the gap parameter g as eps0 = (4 g R + g^2) / (4 R^2) "
    "(Eq. 2, Appendix I); garisenda doesn't make that estimate.",
    "Eq. 8 of Loganathan & Poulos (1998) is misprinted, with "
    "(4 g R + g^2) / R^2 where Eqs. 6, 10 and 12 have / (4 R^2); garisenda "
    "uses / (4 R^2), which Eq. 10 gives at the surface.",
    "The ground loss decays as exp(-1.38 x^2 / (H cot(beta) + R)^2 - "
    "0.69 z^2 / H^2). Eq. 6 has H + R, which is beta = 45 deg; for any other "
    "beta the exponent is garisenda's reading of Fig. 4, where the limit "
    "wedge from the springline reaches the surface at x = H cot(beta) + R "
    "with 25 % of eps0.",
    "The trough width i, used for sampling, the trough's extent and the "
    "figure, is Loganathan & Poulos (1998)'s Eq. 9, a fit to their surface "
    "trough, scaled by (H cot(beta) + R) / (H + R) by garisenda; it isn't the "
    "inflection point of the trough at depth.",
    "Plane strain in a section perpendicular to the tunnel: the face has long "
    "passed and the longitudinal trough is not considered.",
)

RANGE = (
    "Loganathan & Poulos (1998) state no range of depth, ground loss or H/D; "
    "their five cases have H/D from 1.25 to 7.10 and equivalent ground loss "
    "from 0.8 % to 13.7 %."
)
RANGE_LIMIT = "none stated by Loganathan & Poulos (1998)"

SURFACE_VOLUME = (
    "The surface settlement volume is {volume:.3g} % of the tunnel's area, "
    "for an equivalent ground loss of {ground_loss:.3g} %."
)

FloatArray = npt.NDArray[np.float64]
ComplexArray = npt.NDArray[np.complex128]


@judgments(
    equivalent_ground_loss="it depends on the tunneling machine, the "
    "workmanship and the ground, and Loganathan & Poulos (1998) estimate it "
    "from the gap parameter g as eps0 = (4 g R + g^2) / (4 R^2). Pass it as a "
    "pint quantity, e.g. equivalent_ground_loss=1.0 * gs.units.percent.",
    poisson_ratio="it is a property of the ground. Loganathan & Poulos (1998) "
    "take 0.5 for saturated clays under undrained conditions: "
    "poisson_ratio=gs.presets.undrained_poisson_ratio().",
    limit_angle="it sets how far from the tunnel the ground loss reaches. "
    "Loganathan & Poulos (1998) take 45 deg for soft to stiff clays: "
    "limit_angle=gs.presets.clay_limit_angle(), or e.g. "
    "limit_angle=45 * gs.units.degree.",
)
def loganathan_poulos(
    tunnel: IdealizedTunnel,
    *,
    equivalent_ground_loss: object,
    poisson_ratio: object,
    limit_angle: object,
) -> "LoganathanPoulos":
    """Return Loganathan & Poulos (1998)'s ground movements in clay, as a source.

    An elastic half-plane solution with a ground loss that decays away from
    the tunnel, so it gives settlement and horizontal movement at any point
    outside the bore, above and below the crown. With x a point's offset
    from the tunnel's axis in plan (positive to the right), z its depth, H
    the axis depth, R the radius, eps0 the equivalent ground loss, nu
    Poisson's ratio and beta the limit angle:

    - kappa = 3 - 4 nu and L = H cot(beta) + R, in m;
    - the decay of the ground loss, E = exp(-1.38 x^2 / L^2 - 0.69 z^2 / H^2)
      (Eq. 6, with H + R in place of L);
    - settlement (Eq. 10), positive downward, in m:
      S = eps0 R^2 E [-(z - H) / (x^2 + (z - H)^2)
      + kappa (z + H) / (x^2 + (z + H)^2)
      - 2 z (x^2 - (z + H)^2) / (x^2 + (z + H)^2)^2];
    - horizontal movement along the right-hand normal (Eq. 12), in m:
      u_n = -eps0 R^2 E x [1 / (x^2 + (H - z)^2) + kappa / (x^2 + (H + z)^2)
      - 4 z (z + H) / (x^2 + (H + z)^2)^2].
      The paper's x is positive away from the axis and its U_x negative,
      toward the axis, for x > 0; with x the offset to the right it is u_n
      with no change of sign. It is zero over the axis. It comes with the
      solution, from the same elastic field as the settlement, so unlike the
      Gaussian troughs this source takes no ``horizontal_movement`` method.

    The paper writes eps0 R^2 as (4 g R + g^2) / 4 from the gap parameter g
    (Eq. 2). Its surface settlement, Eq. 8, is misprinted with
    (4 g R + g^2) / R^2; Eq. 10 at z = 0 gives
    S = 4 (1 - nu) eps0 R^2 H / (H^2 + x^2) exp(-1.38 x^2 / L^2), which is
    Eq. 8 with / (4 R^2), as Eqs. 6, 10 and 12 have. Below the invert the
    settlement is negative: heave, as Eq. 10 gives.

    The paper's decay has H + R (Eq. 6), from the boundary conditions of
    its Fig. 4: 25 % of eps0 at the surface where a wedge at beta = 45 deg
    from the springline reaches it, x = H + R. For other beta garisenda takes
    the same condition at x = H cot(beta) + R, its reading of Fig. 4.

    The trough width, used to sample the field, to bound the trough's extent
    and to draw it, is Eq. 9, i = 1.15 R (H / 2R)^0.9, scaled by
    L / (H + R) by garisenda, the same at every depth (`width_at`).

    Parameters
    ----------
    tunnel : IdealizedTunnel
        The tunnel.
    equivalent_ground_loss : pint quantity
        eps0, the undrained ground loss at the tunnel, as a fraction of its
        area. A design judgment with no default; a plain number is refused,
        because 1 could be 1 % or 100 %. It isn't the surface volume loss of
        a Gaussian trough: for the same ground the surface trough's volume
        is `surface_volume_loss`, and Loganathan & Poulos (1998, Table 1)
        found the two close in stiff clay and far apart in soft clay. Must be
        more than 0 and less than 100 %.
    poisson_ratio : float or dimensionless quantity
        nu, the ground's Poisson's ratio. A ground parameter with no default;
        0.5 for saturated clays under undrained conditions
        (``gs.presets.undrained_poisson_ratio()``). Must be from 0 to 0.5.
    limit_angle : pint quantity
        beta, the angle from the horizontal of the wedge from the springline
        that bounds the ground loss. A design judgment with no default; a
        plain number is refused. 45 deg for soft to stiff clays
        (``gs.presets.clay_limit_angle()``). Must be more than 0 and less than
        90 deg.

    Returns
    -------
    LoganathanPoulos
        The source; call its `evaluate` for the movement at points.

    Raises
    ------
    TypeError
        If a judgment is missing, or `equivalent_ground_loss` or
        `limit_angle` is a plain number.
    ValueError
        If an input is outside its range or isn't finite.

    Notes
    -----
    Validity: Loganathan & Poulos (1998) state no range of depth, ground loss
    or H/D; their five cases have H/D from 1.25 to 7.10 and equivalent ground
    loss from 0.8 % to 13.7 %. Every point outside the bore is ``"within"``,
    with one flag saying so; there is no crown limit, since the paper
    compares Eq. 12 with measurements below the tunnel's axis (Fig. 2). Points
    inside the bore or above the surface raise.

    Sources: Loganathan & Poulos (1998), Analytical prediction for
    tunneling-induced ground movements in clays, J. Geotech. Geoenviron. Eng.
    124(9), pp. 846-856: Eq. 2, p. 848; Eq. 6 and Fig. 4, pp. 848-849; Eqs. 8
    and 9, p. 849; Eqs. 10 and 12, p. 850; beta = 45 deg, p. 848, after
    Cording & Hansmire (1975); nu = 0.5 and the method's range, p. 854.
    """
    ground_loss, ground_loss_record = record(
        "equivalent_ground_loss",
        equivalent_ground_loss,
        kind="design judgment",
        unit="dimensionless",
        plain_number="refuse",
    )
    ground_loss = float(ground_loss)
    if not 0 < ground_loss < 1:
        raise ValueError(
            "equivalent_ground_loss must be a finite value more than 0 and less "
            f"than 100 %, not {ground_loss:.6g} (as a fraction)."
        )
    nu, nu_record = record(
        "poisson_ratio",
        poisson_ratio,
        kind="ground parameter",
        unit="dimensionless",
        plain_number="read as SI",
    )
    nu = float(nu)
    if not 0 <= nu <= 0.5:
        raise ValueError(
            f"poisson_ratio must be a finite value from 0 to 0.5, not {nu:.6g}."
        )
    beta, beta_record = record(
        "limit_angle",
        limit_angle,
        kind="design judgment",
        unit="radian",
        plain_number="refuse",
    )
    beta = float(beta)
    if not 0 < beta < math.pi / 2:
        raise ValueError(
            "limit_angle must be a finite angle more than 0 and less than 90 deg, "
            f"not {math.degrees(beta):.6g} deg."
        )
    constants = [
        record(
            name,
            value,
            kind="constant or setting",
            unit=unit,
            plain_number="read as SI",
        )[1]
        for name, value, unit in (
            ("depth_tolerance", DEPTH_TOLERANCE, "m"),
            ("critical_distance_sampling", CRITICAL_DISTANCE_SAMPLING, "dimensionless"),
            ("critical_distance_tolerance", CRITICAL_DISTANCE_TOLERANCE, "m"),
        )
    ]
    axis = tunnel.axis_depth
    radius = tunnel.diameter / 2
    reach = axis / math.tan(beta) + radius
    width = (
        WIDTH_FACTOR
        * radius
        * (axis / tunnel.diameter) ** WIDTH_EXPONENT
        * reach
        / (axis + radius)
    )
    source = LoganathanPoulos(
        tunnel=tunnel,
        equivalent_ground_loss=ground_loss,
        poisson_ratio=nu,
        limit_angle=beta,
        reach=reach,
        surface_decay=SURFACE_DECAY / reach**2,
        depth_decay=DEPTH_DECAY / axis**2,
        width=width,
        depth_tolerance=DEPTH_TOLERANCE,
        inputs=(*tunnel.inputs, ground_loss_record, nu_record, beta_record, *constants),
        method=(MethodRecord("Loganathan & Poulos (1998)", EQUATIONS, SOURCES),),
        assumptions=(),
    )
    volume = SURFACE_VOLUME.format(
        volume=100 * source.surface_volume_loss, ground_loss=100 * ground_loss
    )
    caveats = preset_caveats(equivalent_ground_loss, poisson_ratio, limit_angle)
    return dataclasses.replace(
        source, assumptions=(*ASSUMPTIONS, volume, *caveats, *tunnel.assumptions)
    )


@dataclass(frozen=True)
class LoganathanPoulos:
    """Loganathan & Poulos (1998)'s ground movements over a tunnel, as a source.

    Made by `loganathan_poulos`, which documents the equations.

    Attributes
    ----------
    tunnel : IdealizedTunnel
        The tunnel.
    equivalent_ground_loss : float
        eps0, as a fraction.
    poisson_ratio : float
        nu, dimensionless.
    limit_angle : float
        beta, in radians.
    reach : float
        L = H cot(beta) + R, in m.
    surface_decay, depth_decay : float
        a = 1.38 / L^2 and b = 0.69 / H^2, in 1/m^2.
    width : float
        i, the trough width of Eq. 9 scaled by L / (H + R), in m.
    depth_tolerance : float
        Depth in m above the surface within which a point counts as at it.
    inputs : tuple of InputRecord
        Every input as used, the tunnel's included.
    method : tuple of MethodRecord
        The method, its equations and its sources.
    assumptions : tuple of str
        What the method assumes and garisenda can't check.
    """

    tunnel: IdealizedTunnel
    equivalent_ground_loss: float
    poisson_ratio: float
    limit_angle: float
    reach: float
    surface_decay: float
    depth_decay: float
    width: float
    depth_tolerance: float
    inputs: tuple[InputRecord, ...]
    method: tuple[MethodRecord, ...]
    assumptions: tuple[str, ...]

    def width_at(self, depth: float | FloatArray) -> float | FloatArray:
        """Return the trough width i in m at a depth: the same at every depth."""
        if np.ndim(depth) == 0:
            return self.width
        return np.full(np.shape(depth), self.width)

    @property
    def surface_volume_loss(self) -> float:
        """Return the surface trough's volume per unit length over pi R^2.

        V_s = 4 pi (1 - nu) R^2 eps0 e^(a H^2) erfc(H sqrt(a)), the integral
        of the settlement at the surface over the offset, a = 1.38 / L^2;
        derived by garisenda, not given by the paper. As a fraction.
        """
        nu = self.poisson_ratio
        root = self.tunnel.axis_depth * math.sqrt(self.surface_decay)
        if root < ERFCX_ASYMPTOTIC:
            scaled = math.exp(root**2) * math.erfc(root)
        else:
            inverse = 1 / (2 * root**2)
            scaled = (1 - inverse + 3 * inverse**2 - 15 * inverse**3) / (
                root * math.sqrt(math.pi)
            )
        return 4 * (1 - nu) * self.equivalent_ground_loss * scaled

    def evaluate(self, *, x: object, y: object, depth: object) -> Movement:
        """Return the movement and its exact derivatives at points.

        Each term of the brackets of Eqs. 10 and 12 is the real or imaginary
        part of 1/w or 1/w^2, at most times z, with w1 = o + i (z - H) and
        w2 = o + i (z + H):

        - settlement, S = eps0 R^2 E B_S, with
          B_S = Im(1/w1) - kappa Im(1/w2) - 2 z Re(1/w2^2);
        - horizontal movement, u_n = eps0 R^2 E B_X, with
          B_X = -[Re(1/w1) + kappa Re(1/w2) + 2 z Im(1/w2^2)].

        For f analytic in w, d^(a+b) f / do^a dz^b = i^b f^(a+b)(w), with
        (1/w)^(n) = (-1)^n n! / w^(n+1) and (1/w^2)^(n) =
        (-1)^n (n+1)! / w^(n+2); a term z g(w) adds b times the (a, b - 1)
        derivative of g. E is separable, d^(j+k) E / do^j dz^k =
        p_j(o; a) p_k(z; b) E, with p_0 = 1, p_1(t; c) = -2 c t,
        p_2 = 4 c^2 t^2 - 2 c and p_3 = -8 c^3 t^3 + 12 c^2 t, and Leibniz's
        rule gives the derivatives of the products up to a + b = 3. This
        derivation is garisenda's, not the paper's. With g = (n_x, n_y, 0) the
        gradient of the offset o and e_z that of the depth z, a component
        whose indices include b depth indices is the (a, b) derivative times
        g over its other indices, so the Hessian and third derivative are
        symmetric by construction. Every derivative with respect to station
        is zero.

        Parameters
        ----------
        x, y : length or array of lengths
            Plan coordinates, in m if plain numbers.
        depth : length or array of lengths
            Depth below the ground surface, positive downward, in m if plain
            numbers.

        Returns
        -------
        Movement
            Displacement (u_x, u_y, settlement) in m, its gradient, Hessian and
            third derivative, a verdict per point and the flags. Every point
            is ``"within"``, with one ``"within"`` flag saying the paper
            states no range and giving its cases' range.

        Raises
        ------
        ValueError
            If the arrays differ in length, a coordinate isn't finite (naming
            the points), a point is above the ground surface, or a point is
            inside the bore.
        """
        x_m, y_m, depth_m = read_points(
            x, y, depth, surface_tolerance=self.depth_tolerance
        )
        _, offset = self.tunnel.station_offset(x=x_m, y=y_m)
        o = np.asarray(offset, dtype=np.float64)
        check_outside_bore(self.tunnel, o, depth_m)
        return self._movement(o, depth_m)

    def critical_distances(
        self, *, start: object, end: object
    ) -> npt.NDArray[np.float64]:
        """Return where the field's quantities peak or change sign on a segment.

        Found by root-finding on the exact derivatives along the segment
        (`find_critical_distances`), sampled at 1/8 of the feature length and
        refined to 1e-9 m. There is no analytic set.

        What this can miss: two zeros of one function closer together than
        the sampling interval. The feature length is no more than the
        segment's least distance from the tunnel's axis, over which the field
        changes near the bore.

        Parameters
        ----------
        start, end : array of three lengths
            The segment's ends as (x, y, depth), in m if plain numbers.

        Returns
        -------
        numpy.ndarray
            The distances from `start` in m, sorted, within [0, L].

        Raises
        ------
        ValueError
            If the segment is bad or vertical, or a sample can't be evaluated
            (inside the bore or above the surface), naming its distance along
            the segment.
        """
        return find_critical_distances(
            self,
            start=start,
            end=end,
            sampling=CRITICAL_DISTANCE_SAMPLING,
            tolerance=CRITICAL_DISTANCE_TOLERANCE,
        )

    def feature_length(self, *, start: object, end: object) -> float:
        """Return the length in m over which the field changes on a segment.

        The smaller of the trough width i and the segment's least distance
        from the tunnel's axis in the cross-section, the least over the
        segment of sqrt(o^2 + (z - H)^2). The offset o and depth z are linear
        in distance s along it, so the least is at the s that minimizes that
        quadratic, clamped to the segment. Near the bore the field changes
        over that distance, not over i. It is at least R for a segment that
        doesn't enter the bore.

        Raises
        ------
        ValueError
            If an end isn't three finite values, or the segment has zero length.
        """
        start_m, end_m, length = read_segment(start, end)
        _, offsets = self.tunnel.station_offset(
            x=np.array([start_m[0], end_m[0]]), y=np.array([start_m[1], end_m[1]])
        )
        o_start, o_end = (float(value) for value in np.atleast_1d(offsets))
        z_start = float(start_m[2]) - self.tunnel.axis_depth
        z_end = float(end_m[2]) - self.tunnel.axis_depth
        # Per unit distance along the segment.
        o_rate = (o_end - o_start) / length
        z_rate = (z_end - z_start) / length
        rate = o_rate**2 + z_rate**2
        nearest = 0.0
        if rate > 0:
            nearest = min(
                max(-(o_start * o_rate + z_start * z_rate) / rate, 0.0), length
            )
        distance = math.hypot(o_start + nearest * o_rate, z_start + nearest * z_rate)
        return min(self.width, distance)

    def trough_extent(
        self, *, start: object, end: object, multiple: float
    ) -> tuple[float, float] | None:
        """Return where a segment is within m i of the tunnel's axis in plan.

        i, the trough width, is the same at every depth, so the segment may
        change depth. The offset o is linear in distance along a straight
        segment, so the extent is the one interval where |o| <= m i, clipped
        to [0, L]. A segment parallel to the tunnel is all within or all
        beyond.

        Parameters
        ----------
        start, end : array of three lengths
            The segment's ends as (x, y, depth), in m if plain numbers.
        multiple : float
            m, the half-width of the extent in trough widths. Positive.

        Returns
        -------
        tuple of two floats, or None
            The distances from `start` in m where the extent begins and ends,
            within [0, L], or None if no length of the segment is within it.

        Raises
        ------
        ValueError
            If an end isn't three finite values, the segment has zero length,
            or `multiple` isn't positive and finite.
        """
        half_width = read_multiple(multiple) * self.width
        start_m, end_m, length = read_segment(start, end)
        return offset_extent(self.tunnel, start_m, end_m, length, half_width)

    def _movement(self, o: FloatArray, z: FloatArray) -> Movement:
        derivatives = self._section_derivatives(o, z)
        verdict = np.full(len(o), "within")
        flags = (Flag("within", RANGE, RANGE_LIMIT, tuple(range(len(o)))),)
        return Movement(
            *section_tensors(derivatives, self.tunnel.normal),
            verdict,
            flags,
            horizontal_given=np.ones(len(o), dtype=bool),
            horizontal_directions=np.array([[*self.tunnel.normal, 0.0]]),
        )

    def _section_derivatives(self, o: FloatArray, z: FloatArray) -> SectionDerivatives:
        """Return (d S, d u_n) / do^a dz^b for every a + b <= 3."""
        axis = self.tunnel.axis_depth
        radius = self.tunnel.diameter / 2
        kappa = 3 - 4 * self.poisson_ratio
        w1: ComplexArray = o + 1j * (z - axis)
        w2: ComplexArray = o + 1j * (z + axis)

        def power_derivative(w: ComplexArray, power: int, n: int) -> ComplexArray:
            # d^n/dw^n w^-power = (-1)^n (power + n - 1)! / (power - 1)! w^-(power + n)
            factor = (
                (-1) ** n * math.factorial(power + n - 1) / math.factorial(power - 1)
            )
            result: ComplexArray = factor / w ** (power + n)
            return result

        def term(w: ComplexArray, power: int, a: int, b: int) -> ComplexArray:
            result: ComplexArray = 1j**b * power_derivative(w, power, a + b)
            return result

        bracket: dict[tuple[int, int], tuple[FloatArray, FloatArray]] = {}
        for a, b in ORDERS:
            first = term(w1, 1, a, b)
            second = term(w2, 1, a, b)
            square = term(w2, 2, a, b)
            # The z factor of the last term: z g plus b times g one order lower in z.
            last = z * square + (b * term(w2, 2, a, b - 1) if b > 0 else 0)
            bracket[(a, b)] = (
                first.imag - kappa * second.imag - 2 * last.real,
                -(first.real + kappa * second.real + 2 * last.imag),
            )

        def exponential_polynomial(t: FloatArray, decay: float, j: int) -> FloatArray:
            result = np.zeros_like(t)
            for coefficient, decay_power, t_power in EXPONENTIAL_POLYNOMIALS[j]:
                result = result + coefficient * decay**decay_power * t**t_power
            return result

        scale = self.equivalent_ground_loss * radius**2
        decay = scale * np.exp(-self.surface_decay * o**2 - self.depth_decay * z**2)
        along_o = {
            j: exponential_polynomial(o, self.surface_decay, j) for j in range(4)
        }
        along_z = {k: exponential_polynomial(z, self.depth_decay, k) for k in range(4)}

        derivatives: SectionDerivatives = {}
        for a, b in ORDERS:
            settlement = np.zeros_like(o)
            normal = np.zeros_like(o)
            for j in range(a + 1):
                for k in range(b + 1):
                    weight = math.comb(a, j) * math.comb(b, k) * along_o[j] * along_z[k]
                    b_s, b_x = bracket[(a - j, b - k)]
                    settlement = settlement + weight * b_s
                    normal = normal + weight * b_x
            derivatives[(a, b)] = (settlement * decay, normal * decay)
        return derivatives
