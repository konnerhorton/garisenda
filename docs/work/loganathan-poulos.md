# loganathan-poulos: Loganathan & Poulos's closed-form ground movements as a source

## Intent

### Goal
A caller can name Loganathan & Poulos (1998)'s analytical solution as a source and get vertical and horizontal ground
movements at any point outside the bore, above and below the tunnel crown, from closed-form equations. It works with
the profile, superposition, `gs.sweep`, the utility and building checks and the figures, like any other source
(SPEC §3). The limit angle β is a required judgment (decision 3), so the monograph's form can be added later without
changing the API.

### Why
- **Horizontal movement from a published equation.** garisenda's horizontal movement today comes from the trough's
  constant volume (Taylor 1995). Loganathan & Poulos give their own (Eq. 12) and compare it with inclinometers
  (Figs. 2 and 13). The utility checks' axial strain depends on it.
- **Below the crown.** The Gaussian trough is flagged `outside` deeper than the crown (SPEC §5.2), and TODO #3 has
  "movements close to the tunnel, below the crown" open. Eqs. 10 and 12 are defined everywhere in the half-space outside
  the bore, and Fig. 2 compares Eq. 12 with measurements down past the axis.
- **Practice uses it.** The user's own assessment scripts (2026-11-14) offer it alongside Mair et al. (1993) and Oteo
  (2003), with a lateral check between pipe joints. garisenda's jointed pipe check already does that from any source's
  horizontal field. **garisenda implements from the paper only** (decision 1).
- **It isn't a Gaussian trough.** It is Verruijt & Booker (1996)'s elastic half-plane solution with the uniform radial
  ground loss replaced by one that decays away from the tunnel (Eq. 6). It depends on ν, and its width isn't linear in
  depth, so it doesn't fit `TroughWidth`: a new source, not a width method (decision 2).
- **The source, read 2026-11-14:** Loganathan & Poulos (1998), "Analytical prediction for tunneling-induced ground
  movements in clays", *J. Geotech. Geoenviron. Eng.* 124(9), pp. 846–856 (`../sources/`, a scan with no text layer;
  Eqs. 8, 10 and 12 read from a 300 dpi render). What it gives:
  - Eq. 2: the equivalent undrained ground loss ε₀ = (4gR + g²)/(4R²) × 100 %, from the gap parameter g of Lee et al.
    (1992). Appendix I (Eqs. 13–17) estimates g from the machine and the ground.
  - Eqs. 4–6: the nonuniform ground loss ε_x,z = ε₀ exp{−[1.38x²/(H + R)² + 0.69z²/H²]}, from the boundary conditions
    of Fig. 4: 100 % ε₀ above the axis, 25 % at x = H + R on the surface, along a wedge at β = 45°, and 50 % at z = H
    (1.38 and 0.69 are ln 4 and ln 2, rounded). The paper says β ≈ 45° "for soft to stiff clays", after Cording &
    Hansmire (1975) (p. 848).
  - Eq. 8: surface settlement. Eq. 10: settlement at depth. Eq. 12: horizontal movement, negative toward the axis for
    x > 0. H is the axis depth (Fig. 4), R the radius, ν Poisson's ratio. All are undrained and short term, with
    ovalization δ = 0.
  - **Eq. 8 is misprinted:** it has (4gR + g²)/R² where Eqs. 6, 10 and 12 have /(4R²). Eq. 10 at z = 0 gives
    4(1 − ν) R² ε₀ H/(H² + x²) exp[−1.38x²/(H + R)²], which is Eq. 8 with /(4R²).
  - Eq. 9: the surface trough width the solution implies, i/R = 1.15 (H/2R)^0.9. It reproduces Table 2 (Case 1:
    10.08 m, printed 10.1 m).
  - **The case histories can't be golden values.** Case 1 (Heathrow trial tunnel: H = 19 m, D = 8.5 m, g = 58 mm, so
    ε₀ = 1.369 %; Table 1 gives 1.4 %, the text 1.36 %): Eq. 10 at x = z = 0 gives 26.0 mm at ν = 0.5 (104 mm with Eq. 8
    as printed). Table 2 reports 36.3 mm, which needs ν ≈ 0.30. No case states its ν.
  - **ε₀ isn't the surface volume loss.** It is a ground loss at the tunnel. For Case 1 at ν = 0.5, the surface trough
    of Eq. 10 holds 0.878 π R² ε₀. Table 1 compares it with the empirical volume loss: close in stiff clay, far apart in
    soft clay (Thunder Bay 13.7 % against 5.5 %).
  - p. 854: ν "may be taken to be 0.5 for saturated clays under undrained conditions". The method is less satisfactory
    for layered and sandy soils than for uniform clays. Five cases (Table 1), with H/D from 1.25 (Barcelona) to 7.10
    (Green Park).
- **What the Octave scripts do, for comparison only:** they replace (H + R) with (H cot β + R), with β = 45° + φ/2,
  after Loganathan (2011), a Parsons Brinckerhoff monograph not in hand. They also take the empirical volume loss as
  ε₀, use a different width i(φ, H/D), and differ in one sign from Eq. 10 in their extent search.

### Constraints
- **SPEC §3, the source interface:** displacement, gradient, Hessian and third derivative, all exact (no finite
  differences in the source), a verdict per point, flags, `critical_distances()`, `feature_length()` and
  `trough_extent()`. The last two are defined around the Gaussian's i, so the spec has to say what they mean here.
- **SPEC §4:** ε₀, ν and β are judgments: required, keyword-only, no defaults. The paper's β = 45° and ν = 0.5 are
  named, cited presets.
- **SPEC §6:** ε₀ is a percentage and β an angle, so neither takes a plain number.
- **SPEC §2.1, §2.4:** cited from the paper by equation number. Golden values are hand calculations from the printed
  equations, carried at full precision; the case histories can't serve (above).
- **SPEC §2.5, §5:** clays only, by the title; ranges flagged, not raised; a point inside the bore raises.
- **SPEC §10:** a quantity the method doesn't give is never filled in silently.
- **SPEC §12.1:** no new runtime dependency.
- **CLAUDE.md:** test on segments at any angle (a lateral component), and on segments that change depth.

### Out of scope
- **Loganathan (2011)'s β from φ:** until the monograph is in hand. Decision 3 keeps the API ready for it.
- **Estimating g from the machine and ground** (Appendix I, after Lee et al. 1992 and Lo et al. 1984): TODO #35.
- **Verruijt & Booker (1996)'s uniform solution** (Eqs. 7 and 11), and long-term consolidation and ovalization (δ ≠ 0):
  the paper sets δ = 0 and checks only the undrained case.
- **The longitudinal direction and the face:** the solution is plane strain, like the transverse trough (M6 for 3D).
- **How horizontal movement is chosen across methods:** TODO #31. This unit gives Eq. 12, as published.
- **Comparisons with the case histories' measurements:** charts, never digitized (SPEC §2.3).

### SPEC sections touched
- **§3:** a second kind of source, not Gaussian: what `feature_length()` and `trough_extent()` return for it, and that
  superposition doesn't mix it with a Gaussian trough.
- **§4:** presets for β (45°, after Cording & Hansmire 1975, as the paper states) and ν (0.5).
- **§5.2:** its validity: clays, below the crown allowed.
- **§6:** the equivalent ground loss and the limit angle as inputs.
- **§9:** the cross-section draws its settlement and horizontal movement.
- **§13 Q2, TODO #3:** movements below the crown. **TODO #31:** the L&P line. **TODO #34, #35** (new, in the intent
  commit): exact derivatives by Taylor arithmetic; ε₀ from the gap parameter.
- **`docs/reference/sources.md`:** Loganathan & Poulos (1998) verified; Verruijt & Booker (1996), Cording & Hansmire
  (1975) and Loganathan (2011) 🔬.

### Decisions (intent review, 2026-11-14)
1. **Implement from the paper only, never from the user's scripts.** The scripts are third-party code and the repo is
   public. Where they differ from the paper, the paper governs.
2. **A unit of its own, after Oteo's.** It's a new kind of source, not a width method.
3. **β is a required judgment** (the user, 2026-11-14), so Loganathan (2011)'s β = 45° + φ/2 can be added as a named
   preset when the monograph is read, without changing the API. The paper's value is a cited preset, 45° for soft to
   stiff clays (p. 848). The exponent becomes 1.38x²/(H cot β + R)²: that is Fig. 4's boundary condition, the wedge
   from the springline reaching the surface at x = H cot β + R, with 25 % ε₀ there. It reduces to Eq. 6 at β = 45°.
   For any other β it is garisenda's reading of Fig. 4, recorded as such, until the monograph confirms it.

The intent was drafted twice on 2026-11-14; decisions 4–10 come from the second review, which merged the two.

4. **The ground-loss input is ε₀ only,** `equivalent_ground_loss=`, the paper's name, so it isn't confused with
   `volume_loss`. The docstring gives Eq. 2 for ε₀ from g and says ε₀ isn't the surface volume. Rejected: `gap=` as an
   alternative input (a judgment required only sometimes).
5. **Eq. 8's misprint:** garisenda uses /(4R²), consistent with Eqs. 6, 10 and 12, and the docstring says so.
6. **ν is required,** with a named preset of 0.5 for undrained saturated clay, cited to p. 854. Outside 0 ≤ ν ≤ 0.5
   raises.
7. **Validity:** no crown limit, since the paper states no depth range and compares Eq. 12 with measurements below the
   axis (a `within` flag says the method states none); a point inside the bore raises; clay, undrained and short term
   are recorded as assumptions. Points close to the bore aren't flagged.
8. **The width for `trough_extent`, `feature_length`, the building cut-off and the figure comes from Eq. 9,** the
   authors' own, stated as an assumption.
9. **No mixing of methods in a superposition:** `gs.superpose` refuses an L&P source with a Gaussian trough, since
   their ground-loss inputs mean different things.
10. **The derivatives are closed forms derived by hand,** as the Gaussian trough's tables are, so a reviewer can check
    them on paper (the user: consistent with the trough, and easier for others to check). Each term of Eqs. 10 and 12
    is the real or imaginary part of 1/w or 1/w² (w = x + i(z ∓ H)), at most times z; their derivatives follow from
    ∂/∂x = d/dw and ∂/∂z = i d/dw, and the product with the exponential factor from Leibniz's rule. Tested against
    finite differences. Rejected: code generated with sympy (unreadable output, a new dev dependency) and a
    Taylor-arithmetic evaluator (infrastructure ahead of a second user; TODO #34 revisits it for M6).

### Settled in the spec
- The API and preset names; H/D outside the cases' range; Eq. 9's width when β ≠ 45°; reporting the surface volume.

## Spec

### Changes
- **`gs.sources.loganathan_poulos`** (new module `src/garisenda/sources/_loganathan_poulos.py`): the source, its
  `evaluate`, `critical_distances`, `feature_length`, `trough_extent`, `width_at` and `surface_volume_loss`
  (decisions 1–8).
- **`gs.presets`:** `clay_limit_angle()` (45°) and `undrained_poisson_ratio()` (0.5) (decision 9).
- **`gs.superpose`:** refuses a Loganathan & Poulos source together with any other kind (decision 10).
- **The cross-section figure:** draws the source's settlement and horizontal movement to 3 i either side, without the
  ±i inflection marks (decision 11). Nothing else downstream of the source changes: the profile, the checks, the
  building cut-off and `gs.sweep` use the source interface only.
- **SPEC §3:** a bullet for the source, after the transverse trough at depth: what it computes, its width, its
  `feature_length` and `trough_extent`, and that superposition doesn't mix it. The superposition bullet says so too.
  **§2.5:** the crown limit is the Gaussian trough's; Loganathan & Poulos state no depth range, so none is applied.
  **§4:** the two presets. **§13 Q2:** Loganathan & Poulos give movements below the crown for clay; New & Bowers stays
  the candidate for granular ground.
- **`docs/TODO.md`:** #3's "Open" says movements below the crown now come from Loganathan & Poulos for clay, and keeps
  New & Bowers (1994) for granular ground. #31's "Today" says Eq. 12 is used as published, from a field whose volume
  isn't constant (ν < 0.5, the decaying ground loss). Made in the spec commit.
- **`docs/reference/sources.md`:** `loganathan_poulos1998`, verified 2026-11-14, naming Verruijt & Booker (1996),
  Cording & Hansmire (1975), Lee et al. (1992) and Loganathan (2011) as 🔬, not cited for any equation garisenda uses.
- **Docs site:** the below-the-surface guide gains a section on the method, with an example (a pipe at depth beside the
  tunnel, below the crown) and its cross-section; the reference pages list the source and the two presets.
- **`CHANGELOG.md`, Unreleased:** Added, the source and the two presets; Changed, `gs.superpose` refuses mixing it.

### Decisions
1. **The API:** `gs.sources.loganathan_poulos(tunnel, *, equivalent_ground_loss, poisson_ratio, limit_angle)`, all
   required keyword-only design judgments with no defaults (`@judgments`, so a missing one says how to set it).
   - `equivalent_ground_loss` (ε₀): a pint quantity, a plain number refused (`plain_number="refuse"`, as
     `volume_loss`); more than 0 and less than 100 %, or `ValueError`. Recorded as a design judgment.
   - `poisson_ratio` (ν): a plain number or a dimensionless quantity, 0 ≤ ν ≤ 0.5, or `ValueError` (a ratio, not a
     percentage, so a plain number isn't ambiguous). Recorded as a ground parameter (SPEC §4's kind).
   - `limit_angle` (β): an angle, a plain number refused; 0° < β < 90°, or `ValueError`.
   - Recorded method name: `"Loganathan & Poulos (1998)"`.
2. **The field.** With o a point's offset from the axis in plan (x in the paper), z its depth, H the axis depth, R the
   radius, κ = 3 − 4ν, L = H cot β + R, a = 1.38/L², b = 0.69/H², E = exp(−a o² − b z²), and the complex numbers
   w₁ = o + i(z − H) and w₂ = o + i(z + H):
   - settlement S = R² ε₀ E B_S, with B_S = Im(1/w₁) − κ Im(1/w₂) − 2z Re(1/w₂²). That is Eq. 10's bracket term by
     term: −(z − H)/|w₁|², κ(z + H)/|w₂|² and −2z[o² − (z + H)²]/|w₂|⁴.
   - horizontal movement along the right-hand normal, u_n = R² ε₀ E B_X, with B_X = −[Re(1/w₁) + κ Re(1/w₂) +
     2z Im(1/w₂²)]. That is Eq. 12's −o[1/|w₁|² + κ/|w₂|² − 4z(z + H)/|w₂|⁴] term by term (Im(1/w₂²) =
     −2o(z + H)/|w₂|⁴). Eq. 12's x is positive away from the axis on either side and its U_x is negative for x > 0, so
     with x = o it is garisenda's u_n, positive to the right (SPEC §8.1), with no change of sign.
   - the displacement is (n_x u_n, n_y u_n, S), as for the transverse trough, with every station derivative zero.
   - The docstring states Eqs. 10 and 12 as printed, the exponent with L (decision 3 of the intent, garisenda's reading
     for β ≠ 45°), and Eq. 8's misprint (intent decision 5).
   - Below the invert the settlement is negative (heave), as Eq. 10 gives. No flag: it is the method's result.
3. **The derivatives, by hand** (intent decision 10). For each bracket term f(w), analytic in w,
   ∂ᵃ/∂oᵃ ∂ᵇ/∂zᵇ f = iᵇ f⁽ᵃ⁺ᵇ⁾(w), with (1/w)⁽ⁿ⁾ = (−1)ⁿ n!/wⁿ⁺¹ and (1/w²)⁽ⁿ⁾ = (−1)ⁿ (n + 1)!/wⁿ⁺². A term z g(w)
   adds b ∂ᵃ/∂oᵃ ∂ᵇ⁻¹/∂zᵇ⁻¹ g. E is separable: ∂ʲ/∂oʲ ∂ᵏ/∂zᵏ E = p_j(o; a) p_k(z; b) E, with p₀ = 1, p₁(t; c) = −2ct,
   p₂ = 4c²t² − 2c, p₃ = −8c³t³ + 12c²t. Leibniz's rule combines them: ∂ᵃ∂ᵇ(B E) = Σⱼ Σₖ C(a, j) C(b, k)
   ∂ᵃ⁻ʲ∂ᵇ⁻ᵏB · ∂ʲ∂ᵏE, for a + b ≤ 3. The 3D tensors are assembled from these (o, z) derivatives exactly as the
   transverse trough's are, through the offset's gradient (n_x, n_y, 0) and depth's (0, 0, 1). The docstring states the
   rule; it is garisenda's derivation, not the paper's.
4. **The width i_w** (intent decision 8, and settles "Eq. 9's width when β ≠ 45°"):
   i_w = 1.15 R (H/2R)^0.9 · L/(H + R), which is Eq. 9 at β = 45°. Agreed by the user, 2026-11-14: scaling by
   L/(H + R) is garisenda's, so the width follows the decay length that β sets; without it, β < 45° would keep a width
   narrower than its trough, and `feature_length` would sample too coarsely. The same at every depth. Stated as an
   assumption: "The trough width i, used for sampling, the trough's extent and the figure, is Loganathan & Poulos
   (1998)'s Eq. 9, a fit to their surface trough, scaled by (H cot β + R)/(H + R) by garisenda; it isn't the
   inflection point of the trough at depth." Exposed as `width_at(depth)`, which returns i_w at any depth.
5. **`feature_length`** is the smaller of i_w and the segment's least distance from the tunnel's axis in the
   cross-section, min over the segment of √(o² + (z − H)²), found in closed form (o and z are linear in distance along
   it). Near the bore the field changes over that distance, not over i_w. It is at least R for a segment that doesn't
   enter the bore.
6. **`trough_extent`** is where |o| ≤ m i_w, clipped to the segment. i_w doesn't vary with depth, so unlike the
   transverse trough it works on segments that change depth too.
7. **`critical_distances`** by root-finding (`find_critical_distances`), sampled at 1/8 of `feature_length` and refined
   to 1e-9 m, as for the transverse trough. No analytic set exists.
8. **Validity** (intent decision 7).
   - Every point is `within`, with one `within` flag on every point: "Loganathan & Poulos (1998) state no range of
     depth, ground loss or H/D; their five cases have H/D from 1.25 to 7.10 and equivalent ground loss from 0.8 % to
     13.7 %."
   - Agreed by the user, 2026-11-14 (settles "H/D outside the cases' range"): no flag outside the cases' H/D. The
     paper doesn't state its cases as limits, and SPEC §5.2's `marginal` needs a margin a source gives. The range is
     in the flag's text and the docstring. Rejected: `marginal` outside 1.25–7.10 (the first intent's proposal).
   - Points inside the bore (o² + (z − H)² < R²) and above the surface raise, as for the transverse trough.
   - **Assumptions:** clay, undrained and short term, with ovalization neglected (δ = 0, p. 849); less satisfactory for
     layered and sandy ground than for uniform clay (p. 854); ε₀ is a ground loss at the tunnel, not the surface volume
     loss, and the paper's estimate of it from the gap parameter (Eq. 2, Appendix I) isn't made by garisenda; Eq. 8's
     misprint; the exponent with H cot β + R for β ≠ 45°, garisenda's reading of Fig. 4; the width (decision 4); a
     plane-strain section placed perpendicular to the tunnel, as for the transverse trough.
9. **Presets** (intent decisions 3 and 6), each a `gs.presets.Preset` with no row argument:
   - `gs.presets.clay_limit_angle()`: 45°, source "Loganathan & Poulos (1998), p. 848, after Cording & Hansmire
     (1975)", caveat: "β ≈ 45° for soft to stiff clays, from Cording & Hansmire (1975)'s observations, which haven't
     been read."
   - `gs.presets.undrained_poisson_ratio()`: 0.5, source "Loganathan & Poulos (1998), p. 854", caveat: "For saturated
     clays under undrained conditions."
   - Names agreed by the user, 2026-11-14. Rejected: one function with a row argument, while each has a single row.
10. **No mixing** (intent decision 9): `gs.superpose` raises `TypeError` if its sources include a Loganathan & Poulos
    source and any other kind, naming both, and saying their ground-loss inputs mean different things. Several
    Loganathan & Poulos sources superpose as any others do, with the existing assumption that interaction between
    tunnels isn't modeled.
11. **The cross-section** draws the trough to 3 i_w either side of the axis and leaves out the ±i marks, which mark the
    Gaussian's inflection points: i_w isn't this field's. `_width` in `plot/_cross_section.py` returns i_w for the
    reach, and the marks are drawn only for the Gaussian sources.
12. **The surface volume** (settles "reporting the surface volume"): the source has `surface_volume_loss`, V_s/(π R²),
    from the closed form V_s = 4π(1 − ν) R² ε₀ e^(aH²) erfc(H√a), the integral of Eq. 10 at z = 0 over o, garisenda's.
    An assumption states it in the result: "The surface settlement volume is {V_s/(πR²):.3g} % of the tunnel's area,
    for an equivalent ground loss of {ε₀:.3g} %." So a caller comparing with a Gaussian method's volume loss sees the
    difference.

### Sources
- **`loganathan_poulos1998`:** Loganathan, N. & Poulos, H. G. (1998), "Analytical prediction for tunneling-induced
  ground movements in clays", *J. Geotech. Geoenviron. Eng.* 124(9), pp. 846–856: Eq. 2 (p. 848), Eqs. 4–6 and Fig. 4
  (pp. 848–849), Eq. 8 (misprinted) and Eq. 9 (p. 849), Eq. 10 (p. 850), Eq. 12 (p. 850), β ≈ 45° (p. 848), ν = 0.5 and
  the range (p. 854), Tables 1–2. Verified 2026-11-14 against a 300 dpi render of the scan.
- **Verruijt & Booker (1996), Cording & Hansmire (1975), Lee et al. (1992), Loganathan (2011):** 🔬 not read; named in
  `loganathan_poulos1998`'s entry as what the paper builds on, not cited for any equation garisenda uses, so they get
  no entries of their own.

### Acceptance criteria
Golden values are hand calculations from Eqs. 10 and 12 as printed, with ε₀ in place of (4gR + g²)/(4R²), carried at
full precision; every one was also checked against the complex form of decision 2 (to 1e-12). The equations are
closed form, so the tolerance is 1e-9 relative plus half a unit in the 8th figure printed.

Common inputs: a tunnel along x, H = 20 m, D = 6 m (R = 3 m), ε₀ = 1 %, ν = 0.5, β = 45°. So L = 23 m,
a = 1.38/529 = 0.0026086957, b = 0.69/400 = 0.001725, κ = 1.

1. **Settlement and horizontal movement** at (o, z), in m:

   | o | z | S | u_n |
   |---|---|---|---|
   | 0 | 0 | 0.009 | 0 |
   | 5 | 0 | 0.0079357873 | −0.0019839468 |
   | 10 | 0 | 0.0055467461 | −0.002773373 |
   | 0 | 10 | 0.011781816 | 0 |
   | 5 | 10 | 0.0094293153 | −0.0027243009 |
   | 0 | 16 (1 m above the crown) | 0.017504074 | 0 |
   | 5 | 16 | 0.0080306174 | −0.0064591098 |
   | 5 | 20 (beside the bore) | 0.0020500243 | −0.0083322276 |
   | 0 | 25 (below the invert) | −0.0046876528 | 0 |
   | 10 | 30 | −0.00013897587 | −0.00066013537 |

   e.g. (5, 10): Eq. 10's bracket is 10/125 + 1 · 30/925 − 20(25 − 900)/925² = 0.08 + 0.032432432 + 0.020452885
   = 0.13288532; the exponent is 0.0026086957 · 25 + 0.001725 · 100 = 0.23771739, E = 0.78842548; S = 9 · 0.01 ·
   0.13288532 · 0.78842548 = 0.0094293153. At (0, 0), S = 4(1 − ν) R² ε₀/H = 0.009 exactly.
2. **ν and β:** with ν = 0.3, S(0, 0) = 0.0126 and (S, u_n)(5, 10) = (0.011270395, −0.0030311475). With β = 30°
   (L = 37.641016), (S, u_n) = (0.0082668215, −0.0020667054) at (5, 0) and (0.0098226507, −0.0028379426) at (5, 10).
3. **Eq. 8 with /(4R²):** at z = 0, S equals 4(1 − ν) R² ε₀ H/(H² + o²) exp(−a o²) at o = 0, 5, 10 and 30 m, to 1e-12.
4. **Derivatives:** at the surface over the axis, ∂²S/∂o² = −2 · 4(1 − ν) R² ε₀ (1/H² + a)/H = −9.1956522e-5 1/m, and
   ∂u_n/∂o = −R² ε₀ (1 + κ)/H² = −4.5e-4. Every component of the gradient, Hessian and third derivative of S and u_n
   matches central finite differences of the same field at z = 0, 5, 16, 20 and 26 m, o = 0, ±4 and ±9 m (outside the
   bore), and with ν = 0.3 and β = 30°, at the tolerance of the transverse trough's derivative tests; the Hessian and
   third derivative are symmetric.
5. **The width:** `width_at` gives i_w = 10.195534 m at any depth (Eq. 9: 3 · 1.15 · (20/6)^0.9), and 16.685663 m with
   β = 30°.
6. **`feature_length`:** 10.195534 on a level perpendicular segment at z = 0 (least distance 20 m), 10 at z = 10
   (least distance 10 m), and 4 on a level segment at z = 16 (least distance 4 m); on the segment from (−10, −10, 4) to
   (10, 10, 16), the closed-form least distance, checked against dense sampling to 1e-9 m.
7. **`trough_extent`:** with m = 2.5, on a perpendicular segment from o = −50 to 50 m at z = 5, the extent is
   (24.511166, 75.488834) m from its start (2.5 i_w = 25.488834; corrected in build step 3 from 24.511165 and
   75.488835, which were mis-rounded); on the same segment from depth 2 to 12 m it ends at the same offsets, ±2.5 i_w
   (it doesn't need a level segment); a segment parallel to the tunnel is all within or `None`.
8. **Critical distances** on a level segment at z = 10 m perpendicular to the tunnel, at 45° to it, and on the segment
   from (−10, −10, 4) to (10, 10, 16): each is a zero of one of the eight functions to 1e-9 m, and none of the eight
   changes sign between neighboring critical distances on a dense sampling (h = i_w/200).
9. **Surface volume:** `surface_volume_loss` = 0.84355601 ε₀ = 0.0084355601 (V_s = 0.23850984 m²), equal to the
   numerical integral of S at z = 0 over o (±2000 m) to 1e-8 relative; 1.1809784 ε₀ with ν = 0.3 and 1.1143393 ε₀ with
   β = 30°. The assumption that states it is in the result.
10. **Validity:** every point `within`, with the one flag naming the cases' range; a point at (0, 18) or (2.9, 20)
    raises (inside the bore), as does a point above the surface; the result's verdict is `within` at H/D = 0.6 and
    10.
11. **Missing and bad judgments:** a missing `equivalent_ground_loss`, `poisson_ratio` or `limit_angle` is a
    `TypeError` naming it and how to set it; ε₀ or β as a plain number is a `TypeError` showing how to write it;
    ε₀ ≤ 0 or ≥ 100 %, ν < 0 or > 0.5, β ≤ 0° or ≥ 90°, and any NaN or infinity raise `ValueError`.
12. **Presets:** `clay_limit_angle()` is 45° and `undrained_poisson_ratio()` 0.5, each with its source and caveat; a
    source built from them records them by preset name and source, and the caveats join the result's assumptions.
13. **No mixing:** `gs.superpose` of a Loganathan & Poulos source with a `transverse_trough` or a
    `transverse_surface_trough` raises `TypeError` naming both; two Loganathan & Poulos sources 15 m apart superpose
    with sums of their fields.
14. **The checks work:** `check_continuous_pipe`, `check_jointed_pipe` and `check_building` on the source, on a utility
    at z = 10 m (perpendicular and at 45°) and at z = 20 m beside the bore (offset ≥ 4 m), give every check a value and
    the figures draw; the cross-section has no ±i marks for it and reaches 3 i_w either side.
15. **Recorded:** the result's inputs hold `equivalent_ground_loss`, `poisson_ratio` and `limit_angle` with their kinds;
    the method record cites Eqs. 10 and 12 (p. 850) and the exponent of Eq. 6; the assumptions are decision 8's, the
    width's and the surface volume. `tests/test_published_text.py` passes.
16. **Sweep:** `gs.sweep` over `equivalent_ground_loss` and over `poisson_ratio` records each value as used.
17. **Segments at any angle:** on a level segment at z = 10 m at 45° to the tunnel, the movement at the point with
    o = 5 m is (S, u_n) = (0.0094293153, −0.0027243009), with u_n split into x and y by the tunnel's normal.

## Plan

Sessions: steps 1–5 Opus, 6–7 Sonnet (new session), 8 Opus (new session). Each step green on
`uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest` before its commit.

### 1. `loganathan-poulos: share the section's derivative tensors` (Opus)
A refactor, no behavior change.
- New `src/garisenda/sources/_section.py`: `section_tensors(derivatives, normal) -> tuple[FloatArray, ...]`, the
  `tensor(order)` closure moved out of `TransverseTrough._movement`: from the (o, z) partials {(a, b): (S, u_n)} for
  a + b ≤ 3 and the tunnel's normal, the displacement, gradient, Hessian and third derivative, shapes (N, 3, 3, ...).
- `src/garisenda/sources/_transverse_trough.py`: `_movement` calls it.
- Tests: the existing trough tests pass unchanged.

### 2. `loganathan-poulos: add Loganathan & Poulos's field` (Opus)
- New `src/garisenda/sources/_loganathan_poulos.py`: `loganathan_poulos(tunnel, *, equivalent_ground_loss,
  poisson_ratio, limit_angle)` with `@judgments`; `record()` for each (ε₀: design judgment, dimensionless,
  `plain_number="refuse"`; ν: ground parameter, dimensionless, "read as SI"; β: design judgment, unit radian,
  `plain_number="refuse"`), range checks raising `ValueError` (spec decision 1). A frozen dataclass
  `LoganathanPoulos` holding the tunnel, ε₀, ν, β, L, a, b, i_w, the records, method and assumptions.
- `evaluate`: `read_points`, `station_offset`, `check_outside_bore`, then `_movement(o, z)`: B_S and B_X and their
  (o, z) partials to the third from the complex terms (spec decision 3), the separable p_j(o; a) p_k(z; b), Leibniz's
  rule, times R² ε₀; then `section_tensors`. Module constants for the rule's tables, each commented with what it is.
- `width_at(depth)` (i_w, spec decision 4) and `surface_volume_loss` (spec decision 12, `math.erfc`).
- Docstring: Eqs. 10 and 12 as printed, the exponent with H cot β + R, Eq. 8's misprint, the derivative rule as
  garisenda's, ε₀ against the surface volume, the cases' range; sources cited to page and equation.
- `src/garisenda/sources/__init__.py`: export `loganathan_poulos` and `LoganathanPoulos`;
  `docs/site/reference/sources.md` lists them (a test checks every public name has an entry).
- Tests, new `tests/sources/test_loganathan_poulos.py`: criteria 1, 2, 3, 5, 9, 11, 17, with a `golden()` helper (1e-9
  relative plus half a unit in the 8th figure); volume by the trapezoid rule by hand (no `np.trapz`). New
  `tests/sources/test_loganathan_poulos_properties.py`: criterion 4 (the two hand derivatives; central differences on
  every component at the listed points and with ν = 0.3, β = 30°; symmetry).

### 3. `loganathan-poulos: find its critical distances, feature length and extent` (Opus)
- `_loganathan_poulos.py`: `feature_length` (spec decision 5: the least of √(o² + (z − H)²) on the segment in closed
  form, clamped to it, against i_w), `trough_extent` (decision 6, `read_multiple`, `offset_extent` with m i_w, no level
  check) and `critical_distances` (decision 7, `find_critical_distances` at 1/8 and 1e-9 m).
- Tests: criteria 6, 7, 8 in `test_loganathan_poulos.py` (8 against dense sampling, as `tests/sources/test_critical.py`
  does).

### 4. `loganathan-poulos: flag its range, record its assumptions and add the presets` (Opus)
- `_loganathan_poulos.py`: the `within` flag on every point (spec decision 8, with the cases' H/D and ε₀ ranges); the
  assumptions (decision 8's list, the width's, and the surface volume line of decision 12, formatted from the inputs);
  the method record citing Eqs. 6, 10 and 12.
- `src/garisenda/presets.py`: `clay_limit_angle()` and `undrained_poisson_ratio()` (spec decision 9), each a `Preset`
  with its source and caveat; `docs/site/reference/presets.md` lists them.
- Tests: criteria 10, 15 in `test_loganathan_poulos.py`; 12 in `tests/test_presets.py` and
  `test_loganathan_poulos.py` (records and caveats on a result); `tests/test_published_text.py` passes.

### 5. `loganathan-poulos: refuse mixing it in a superposition, and run the checks on it` (Opus)
- `src/garisenda/sources/_superposition.py`: `superpose` raises `TypeError` when its sources, looking through nested
  superpositions, include a `LoganathanPoulos` and any other kind, naming both (spec decision 10).
- Tests: criterion 13 in `tests/sources/test_superposition.py`; 14's checks (`check_continuous_pipe`,
  `check_jointed_pipe`, `check_building` at z = 10 m perpendicular and at 45°, and at z = 20 m beside the bore) in
  `test_loganathan_poulos.py`; 16 in `tests/test_sweep.py`.

### 6. `loganathan-poulos: draw it on the cross-section` (Sonnet)
- `src/garisenda/plot/_cross_section.py`: a `LoganathanPoulos` is drawn at the utility's depth, as a trough at depth is
  (`deep`); `_width` returns i_w for the reach; the ±i marks (`gid="inflection"`) are drawn only for the Gaussian
  sources (spec decision 11). Its docstring says so.
- Tests: criterion 14's figure part in `tests/plot/test_cross_section.py` (no `inflection` artist; the x range reaches
  3 i_w either side; the panel says the depth).

### 7. `loganathan-poulos: document the method` (Sonnet)
- `docs/site/guides/below-the-surface.md`: a section on Loganathan & Poulos's method: its inputs (ε₀ isn't the volume
  loss, with Eq. 2 for g), the presets, no crown limit, heave below the invert, horizontal movement as published, and
  not mixing it with the Gaussian troughs. Its example in `docs/site/examples/below-the-surface.py`: a pipe at 20 m,
  beside the bore, below the crown, with its cross-section figure.
- Tests: the docs examples run (`tests/docs`), and the strict docs build is clean.

### 8. `loganathan-poulos: close out` (Opus)
- `CHANGELOG.md` Unreleased: Added the source and the two presets; Changed, `gs.superpose` refuses mixing it.
- `STATUS.md` (done; next TODO #31); `SPEC.md` re-checked against what shipped (§2.5, §3, §4, §13 Q2); `docs/TODO.md`
  #3 and #31.
- Look at the guide's figures against the spec. Full CI, Python 3.13 and 3.14, lowest-direct, strict docs build. Merge
  `--no-ff` after approval.

### Criteria → tests
| Criterion | Step | Where |
|---|---|---|
| 1–3, 5, 9, 11, 17 | 2 | `tests/sources/test_loganathan_poulos.py` |
| 4 | 2 | `tests/sources/test_loganathan_poulos_properties.py` |
| 6–8 | 3 | `test_loganathan_poulos.py` |
| 10, 12, 15 | 4 | `test_loganathan_poulos.py`, `tests/test_presets.py`, `tests/test_published_text.py` |
| 13 | 5 | `tests/sources/test_superposition.py` |
| 14 (checks), 16 | 5 | `test_loganathan_poulos.py`, `tests/test_sweep.py` |
| 14 (figure) | 6 | `tests/plot/test_cross_section.py` |
