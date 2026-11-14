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
- **The source, read 2026-11-14:** Loganathan & Poulos (1998), "Analytical prediction for tunneling-induced ground
  movements in clays", *J. Geotech. Geoenviron. Eng.* 124(9), pp. 846–856 (`../sources/`). What it gives:
  - Eq. 2: the equivalent undrained ground loss ε₀ = (4gR + g²)/(4R²) × 100 %, from the gap parameter g of Lee et al.
    (1992). Appendix I (Eqs. 13–17) estimates g from the machine and the ground.
  - Eqs. 4–6: the nonuniform ground loss ε_x,z = ε₀ exp{−[1.38x²/(H + R)² + 0.69z²/H²]}, from the boundary conditions
    of Fig. 4: 100 % ε₀ above the axis, 25 % at x = H + R on the surface, along a wedge at β = 45°. The paper says
    β ≈ 45° "for soft to stiff clays", after Cording & Hansmire (1975) (p. 848).
  - Eq. 8: surface settlement. Eq. 10: settlement at depth. Eq. 12: horizontal movement. H is the axis depth, R the
    radius, ν Poisson's ratio. All are undrained and short term, with ovalization δ = 0.
  - Eq. 9: the surface trough width the solution implies, i/R = 1.15 (H/2R)^0.9.
  - p. 854: ν "may be taken to be 0.5 for saturated clays under undrained conditions". The method is less satisfactory
    for layered and sandy soils than for uniform clays. Five cases (Table 1), with H/D from 1.25 (Barcelona) to 7.10
    (Green Park), and ε₀ from 0.8 % to 13.7 %, which differs from the empirical volume loss in some cases (Thunder Bay
    13.7 % against 5.5 %).
- **What the Octave scripts do, for comparison only:** they replace (H + R) with (H cot β + R), with β = 45° + φ/2, after
  Loganathan (2011), a Parsons Brinckerhoff monograph not in hand. They also take the empirical volume loss as ε₀, use a
  different width i(φ, H/D), and differ in one sign from Eq. 10 in their extent search.

### Constraints
- **SPEC §3, the source interface:** displacement, gradient, Hessian and third derivative, all exact (no finite
  differences in the source), a verdict per point, flags, `critical_distances()`, `feature_length()` and
  `trough_extent()`. The last two are defined around the Gaussian's i, so the spec has to say what they mean here.
- **SPEC §4:** ε₀ (or g), ν and β are judgments: required, keyword-only, no defaults. The paper's β = 45° and ν = 0.5
  can be named, cited presets.
- **SPEC §2.1, §2.4:** cited from the paper by equation number. Golden values are hand calculations from the printed
  equations, and if possible the paper's own figures (Table 2's maximum surface settlements, by this study).
- **SPEC §2.5, §5:** clays only, by the title; ranges flagged, not raised; a point inside the bore raises.
- **SPEC §10:** a quantity the method doesn't give is never filled in silently.
- **CLAUDE.md:** test on segments at any angle (a lateral component), and on segments that change depth.

### Out of scope
- **Loganathan (2011)'s β from φ:** until the monograph is in hand. Decision 3 keeps the API ready for it.
- **Estimating g from the machine and ground** (Appendix I, after Lee et al. 1992): the caller gives g or ε₀. A later
  unit could add it as a named method if needed.
- **Long-term consolidation and ovalization** (δ ≠ 0 in Eqs. 7 and 11): the paper sets δ = 0 and checks only the
  undrained case.
- **The longitudinal direction and the face:** the solution is plane strain, like the transverse trough (M6 for 3D).
- **Oteo's method:** `docs/work/oteo-trough-width.md`, first.

### SPEC sections touched
- **§3:** a second kind of source, not Gaussian: what `feature_length()` and `trough_extent()` return for it.
- **§4:** presets for β (45°, after Cording & Hansmire 1975, as the paper states) and perhaps ν (0.5).
- **§5.2:** its validity range: clays, the case histories' H/D, below the crown allowed.
- **§9:** the cross-section draws its settlement and horizontal movement, labeled as Loganathan & Poulos.
- **§13 Q2, TODO #3:** movements below the crown.
- **`docs/reference/sources.md`:** Loganathan & Poulos (1998) verified; Loganathan (2011) 🔬.

### Decisions (intent review, 2026-11-14)
1. **Implement from the paper only, never from the user's scripts.** The scripts are third-party code and the repo is
   public. Where they differ from the paper, the paper governs.
2. **A unit of its own, after Oteo's.** It's a new kind of source, not a width method.
3. **β is a required judgment** (the user, 2026-11-14), so Loganathan (2011)'s β = 45° + φ/2 can be added as a named
   preset when the monograph is read, without changing the API. The paper's value is a cited preset, 45° for soft to
   stiff clays (p. 848). The exponent becomes 1.38x²/(H cot β + R)²: that is Fig. 4's boundary condition, the wedge
   from the springline reaching the surface at x = H cot β + R, with 25 % ε₀ there. It reduces to Eq. 6 at β = 45°.
   For any other β it is garisenda's reading of Fig. 4, recorded as such, until the monograph confirms it.

### 🟡 To settle in the spec
- **The ground loss input:** ε₀ or g, exactly one of them. ε₀ is not the empirical volume loss (Table 1), and the name
  has to stop a caller passing one for the other. Proposed: `equivalent_ground_loss=` or `gap=`, exactly one. The
  result reports the implied surface volume loss, for comparison with the Gaussian methods.
- **The API name:** proposed `gs.sources.loganathan_poulos(tunnel, *, ...)`.
- **The equations at high resolution.** Eqs. 10 and 12 are to be transcribed from a high-resolution render and checked
  term by term, including the sign convention for x, z and settlement against SPEC §8.1. Their limits are checked
  against Eq. 8 at z = 0 and against the case figures.
- **Derivatives.** Up to third order, exact. Proposed: derived symbolically during development, with the generated
  expressions checked into the source and tested against finite differences (SPEC §2.4).
- **Validity flags:** clays (an assumption the docstring states, since garisenda can't check the ground); H/D outside
  1.25–7.10, the case histories' range (proposed `marginal`, since the paper states no limit); β and ν outside their
  physical ranges raise.
- **`feature_length()` and `trough_extent()`:** proposed in terms of Eq. 9's i, or of the decay length H cot β + R.
