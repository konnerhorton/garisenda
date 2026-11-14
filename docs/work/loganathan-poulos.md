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
- **What the Octave scripts do, for comparison only:** they replace (H + R) with (H cot β + R), with β = 45° + φ/2, after
  Loganathan (2011), a Parsons Brinckerhoff monograph not in hand. They also take the empirical volume loss as ε₀, use a
  different width i(φ, H/D), and differ in one sign from Eq. 10 in their extent search.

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
