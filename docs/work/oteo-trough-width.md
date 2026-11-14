# oteo-trough-width: Oteo's trough width at depth, in place of the linear width

## Intent

### Goal
A caller can name Oteo's method for the transverse trough below the surface, `gs.sources.transverse_trough(tunnel, *,
volume_loss, trough_width=<an Oteo method>)`, and get the published Madrid procedure: a Gaussian trough whose width
shrinks linearly to zero at the invert and whose volume at depth is θ times the volume at the surface. In the same unit,
`gs.sources.linear_trough_width` is removed (TODO #28), so every width method garisenda offers at depth is a published
one. Granular ground then has a method at depth again (SPEC §13 Q2).

### Why
- **TODO #28 (decided at checkpoint 1):** the linear width i = k (z₀ − z) has no source. It is to be removed and Oteo's
  published method added instead.
- **Practice uses it.** The user's own assessment scripts (2026-11-14) offer three methods side by side for utilities and
  structures at depth: Mair et al. (1993), Oteo (2003) and Loganathan & Poulos. garisenda has only the first. The
  scripts are third-party code and stay outside the repo: **garisenda implements from the papers only** (decision 1).
  They were read for the methods' names and the inputs they take.
- **The sources, read 2026-11-14** (local copies in `../sources/`, with English notes in `../sources/translations/`):
  - **Oteo, Rodríguez Ortiz & Mendaña (2003)**, *Revista de Obras Públicas* 3429, pp. 49–67, in Spanish, §4 and
    Fig. 13 (p. 61). As printed: V_s,z ≈ θ V_s,0; V_s,0 = 2.5 i₀ δ₀,max; i_z = i₀ (1 − 2z/(2H + D));
    δ_z,max = δ₀,max (2H + D)/(2H + D − 2z) · θ; θ a "correction coefficient (0.8–1.0)", with nothing on how to
    choose it. H is drawn to the tunnel axis, so i_z reaches zero at the invert, z = H + D/2. No validity range is
    stated, and no horizontal movement is given.
  - **Díez Rubio & Oteo (2014)**, *ROP* 3557, pp. 55–68, Fig. 10 (p. 62), credits the procedure at depth to Oteo (2003)
    and reprints it unchanged. So the 2003 paper is the primary for the depth relation, not the 1999 Madrid Model paper.
    It also restates, after Oteo & Sagaseta (1974), the surface width i/D = η (0.52 H/D − 0.21), H the axis depth, with
    η from 0.75 (Quaternary) to 1.25 (*peñuelas* and gypsum). The 2003 paper gives the same formula, η 0.75–1.25 without
    the soils, and the alternative i = α H with α ≈ 0.5–0.6 from Madrid measurements.
  - **Not found free (searched 2026-11-14):** Oteo, Arnaiz, Trabada & Melis (1999), the Madrid Model, WTC '99 Oslo.
    **Not looked for:** Sagaseta & Oteo (1974), the original of the width formula.
- **What the Octave scripts do, for comparison only:** the same equations as Fig. 13, with i₀ = k H from the caller's
  k and θ applied at every depth, including the surface.

### Constraints
- **SPEC §2.1:** each equation is cited to the source it was read in. Oteo (2003) is the primary for the depth relation.
  The surface width i/D = η (0.52 H/D − 0.21) is cited from Oteo's own restatements, naming Sagaseta & Oteo (1974) as
  the original, which stays 🔬 until read: the exception for a review by the method's own authors.
- **SPEC §2.3:** charts are never digitized. The Madrid Model's settlement-volume chart (2003 Fig. 12) and the
  comparison in Fig. 14 aren't used, except perhaps as a figure check in the docs.
- **SPEC §3:** the method is a width method for the existing `transverse_trough`, a `Source` with exact derivatives up
  to the third, critical distances by root-finding, and `trough_extent`.
- **SPEC §4:** θ and the surface width are judgments: required, keyword-only, no defaults. The published ranges
  (θ 0.8–1.0; η 0.75–1.25) can only come as named, cited presets or validity checks.
- **SPEC §2.5, §5:** outside a range it is flagged, not raised. A point inside the bore still raises.
- **SPEC §10:** a quantity the method doesn't give is never filled in silently.
- **CLAUDE.md:** test on segments at any angle and on segments that change depth. Golden values are hand calculations
  from the printed equations, compared at the stated tolerance plus half a unit in the last digit.

### Out of scope
- **Loganathan & Poulos (1998):** a separate unit, `docs/work/loganathan-poulos.md`.
- **Settlement volume from the Madrid Model chart** (2003 Fig. 12): a chart, never shipped.
- **Díez Rubio & Oteo (2014)'s volume law in H_P/D for EPB tunnels:** an equation, so it could become a named volume loss
  preset, but it is a separate decision. It goes to TODO with the trigger "when presets for volume loss are designed".
- **Oteo & Sagaseta (1981)'s δ_max = Ψ (0.85 − ν) γ D²/E:** no values of Ψ are given, so it can't be used. Noted in
  TODO #3.
- **Real alignments, the longitudinal trough:** M5, M6.

### SPEC sections touched
- **§3:** the transverse trough at depth: Oteo's method replaces the linear one, and a trough's volume may change with
  depth (θ).
- **§5.2:** the crown limit, now applied to Mair's method and to Oteo's however the spec decides, no longer to the linear
  width.
- **§4:** any preset for θ or the surface width.
- **§13 Q2, TODO #3, TODO #28:** a method at depth for granular ground. TODO #28 closes, and #3 records what's left.
- **TODO #31 (new, in the intent commit):** a comprehensive look at horizontal movement across all methods.
- **`docs/reference/sources.md`:** Oteo et al. (2003) and Díez Rubio & Oteo (2014), verified; Sagaseta & Oteo (1974)
  and Oteo et al. (1999) 🔬.
- **Docs:** the below-the-surface guide (its linear method and k-sweep section), the sweep tests and examples that use
  `linear_trough_width`, and `CHANGELOG.md` (a removal and an addition).

### Decisions (intent review, 2026-11-14)
1. **Implement from the papers only, never from the user's scripts.** The scripts are third-party code and the repo is
   public. Where they differ from a paper, the paper governs and the difference is noted here, not in published text.
2. **Two units, Oteo first.** Oteo's method fits the existing trough and closes TODO #28. Loganathan & Poulos is a new
   source, in its own unit.
3. **Both surface widths, as separate named choices:** the caller's k, i₀ = k H, and Oteo & Sagaseta's
   i₀ = η D (0.52 H/D − 0.21), with η the judgment. The method's own width is available, and a caller can still use the
   k from a project's design basis. Whichever is used is recorded. Rejected: offering only one of them.
4. **θ = 1 at the surface (z = 0).** The printed equation gives θ δ₀,max at z = 0, which would make θ scale the surface
   trough too. The user's reading: θ is the ratio of the volume at depth to the volume at the surface (V_s,z ≈ θ V_s,0),
   so at the surface it is 1 by definition. The docstring states that this departs from the equation as printed, and
   why.
5. **Horizontal movement is reported as not given, and flagged.** Oteo gives none, and garisenda's constant-volume
   derivation doesn't hold when θ < 1. It is never filled in (SPEC §10); a check that needs it says what is missing.
   Rejected for now: deriving it from the trough's volume change, which would be garisenda's own method. How garisenda
   handles horizontal movement across all its methods needs a comprehensive look of its own: TODO #31.

### 🟡 To settle in the spec
- **How θ reaches the caller's value below the surface.** Decision 4 fixes θ = 1 at z = 0, and the printed equation
  applies the caller's θ at any depth. Taken literally, that is a step just below the surface. Options: the step, as
  printed for z > 0, or a variation with depth, which no source gives. Proposed: the step, stated in the docstring, with
  a test at both sides of it.
- **What "not given" looks like in a result**, for decision 5: how the displacement, its derivatives and the checks that
  use them (axial strain, joint pull-out) report a missing component, and the flag's wording.
- **The API.** `TroughWidth` holds fixed coefficients, but Oteo's i(z) depends on D as well as H. Proposed: an Oteo
  method object built from the caller's judgments, evaluated against the tunnel's axis depth and diameter. This needs
  `TroughWidth.at()` to see the diameter, or a small protocol both methods meet.
- **Validity.** No range is stated. Options for depth: the crown (as for Mair), the axis, or the invert, where the width
  reaches zero. Proposed: the crown limit, by garisenda's choice, as now, and say so. Ranges for θ (0.8–1.0) and η
  (0.75–1.25) are flagged `outside` beyond them. The method was developed for Madrid ground, which the docstring states
  as an assumption.
- **Volume loss.** Oteo's V_s is the surface settlement volume, the same quantity as garisenda's V_L A. To be confirmed
  when the equations are written out.

## Spec

### Changes
- **`gs.sources` (`_trough_width.py`):** two new width methods, `oteo_trough_width` and `oteo_sagaseta_trough_width`
  (decision 1); `linear_trough_width` and its name, source and assumption constants are removed. `TroughWidth` is
  resolved against the tunnel's axis depth and diameter, and carries θ (decision 2).
- **`gs.sources.transverse_trough`:** settlement scaled by θ below the surface (decision 3); horizontal movement from
  constant volume for Oteo's methods too, as garisenda's derivation (decision 4); the crown limit applied to Oteo's
  methods by garisenda (decision 6); range flags for θ and η (decision 6). Its `HOW` text, docstring, equations, sources
  and assumptions name Mair's and Oteo's methods. Nothing downstream of the source changes.
- **SPEC §3:** the transverse trough at depth lists Mair's and Oteo's methods, the width as i(z) = c₀ z₀ + c₁ (z₀ − z)
  with (c₀, c₁) resolved from the tunnel, the volume θ V_L A below the surface, and horizontal movement from constant
  volume, derived by garisenda for Oteo's methods. **§2.5:** the crown limit is applied to Oteo's methods, not the
  linear one. **§13 Q2:** Oteo's method is the method at depth for granular ground until a granular-specific one is
  read; the question stays open.
- **`docs/TODO.md`:** #28 deleted (closed into SPEC §3). #3's "Open" drops "to replace the linear width (#28)". #31's
  "Today" says Oteo's horizontal movement is garisenda's constant-volume derivation (decision 4), which the paper
  doesn't give, in place of "reports it as not given and flags it". New item #32: Díez Rubio & Oteo (2014)'s volume law
  as a volume loss preset, trigger "when presets for volume loss are designed". New item #33, 🔬: Sagaseta & Oteo
  (1974) and Oteo et al. (1999). All made in the spec commit.
- **`docs/reference/sources.md`:** `oteo2003` and `diezrubio_oteo2014`, verified 2026-11-14; `sagaseta_oteo1974` and
  `oteo1999` 🔬.
- **Docs site:** the below-the-surface guide replaces the linear method with Oteo's, and its k sweep sweeps
  `oteo_trough_width`'s k; the reference page lists the new functions; every example using `linear_trough_width` moves
  to Mair's or Oteo's method.
- **Tests:** tests that check assessments against merged hand values move to a test-only width with (c₀, c₁) = (0, k)
  (amended at plan review, see `## Plan`); the linear method's own tests go, its identity with
  `transverse_surface_trough` replaced by criterion 3.
- **`CHANGELOG.md`, Unreleased:** Added, the two Oteo methods; Removed, `linear_trough_width`; Changed, `TroughWidth`'s
  attributes.

### Decisions
1. **Two functions, one per surface width** (intent decision 3), both required keyword-only judgments, no defaults:
   - `gs.sources.oteo_trough_width(*, trough_width_parameter, depth_volume_ratio)`: i₀ = k z₀, Oteo et al. (2003)'s
     alternative i = α H (p. 59), with the caller's k. Named `trough_width_parameter` as in `transverse_surface_trough`,
     so a k sweep reads the same; the docstring says it is Oteo's α and quotes the paper's 0.5–0.6 from Madrid
     measurements.
   - `gs.sources.oteo_sagaseta_trough_width(*, ground_parameter, depth_volume_ratio)`: i₀ = η D (0.52 z₀/D − 0.21),
     after Sagaseta & Oteo (1974), cited from Oteo et al. (2003, p. 59) and Díez Rubio & Oteo (2014, p. 61).
   - k and η are plain numbers read as ratios, or dimensionless quantities, positive and finite, as k is today. θ
     (`depth_volume_ratio`) the same: the paper gives it as a plain ratio (0.8–1.0), never in percent, so a plain number
     isn't ambiguous as volume loss is. A value of θ given in percent by mistake (90) is outside its range and flagged
     (decision 6), not silently used.
   - Recorded names: `"Oteo et al. (2003), i0 = k z0"` and `"Oteo et al. (2003), i0 after Sagaseta & Oteo (1974)"`.
   - The names `oteo_sagaseta_trough_width`, `ground_parameter` and `depth_volume_ratio` agreed 2026-11-14. Rejected: one
     function with mutually exclusive `trough_width_parameter=` or `ground_parameter=` (a judgment that is required only
     sometimes, which `@judgments` can't state).
2. **`TroughWidth` is resolved against the tunnel.** Every method's width is linear in depth, so the trough keeps i(z) =
   c₀ z₀ + c₁ (z₀ − z) and its derivative tables; only (c₀, c₁) now depend on the tunnel. `TroughWidth` gets
   `coefficients(*, axis_depth, diameter) -> (c0, c1)` and `at(*, depth, axis_depth, diameter)`, in place of the
   `surface_coefficient` and `rate` attributes, and an attribute `depth_volume_ratio` (θ; 1 for Mair's).
   `transverse_trough` resolves (c₀, c₁) once, when it is built. For Oteo, with z_i = z₀ + D/2 the invert's depth:
   - i(z) = i₀ (1 − 2z/(2z₀ + D)) = i₀ (z_i − z)/z_i (2003, Fig. 13, H = z₀);
   - so c₁ = i₀/z_i and c₀ = i₀ D/(2 z₀ z_i). For Mair's, (0.175, 0.325) as now.
3. **θ below the surface, as a step at the surface** (settles the intent's first 🟡). With Q = V_L A/√(2π): S(o, z) =
   θ(z) (Q/i) exp(−r²/2), r = o/i, with θ(z) = 1 for z ≤ 1 mm (the trough's depth tolerance, within which a point is at
   the surface) and the caller's θ deeper. So the volume is V_L A at the surface and θ V_L A below it, and the depth
   derivatives are those of today's trough times θ(z); at a surface point every value and derivative is the θ = 1
   field's.
   - This is Fig. 13 as printed for z > 0, since δ_z,max = δ₀,max (2H + D)/(2H + D − 2z) θ = θ δ₀,max i₀/i_z, and intent
     decision 4 at z = 0. The docstring states both, and that the step is garisenda's reading. Rejected: a variation of
     θ with depth, which no source gives.
   - **Volume loss is the surface volume** (settles the intent's last 🟡): Oteo's V_s,0 is the settlement volume per unit
     length as a percentage of the excavated area (2003, p. 59; 2014, p. 61), which is garisenda's V_L A.
   - **√(2π), not 2.5:** V_s,0 = 2.5 i₀ δ₀,max is printed with √(2π) rounded. garisenda uses √(2π), as in every Gaussian
     trough, so the surface trough is the same function for every method; the docstring says so.
4. **Horizontal movement from constant volume, as for Mair's method** (user, 2026-11-14; replaces intent decision 5,
   which reported it as not given, so that the checks that need it still work).
   - Below the surface θ is constant, so the trough is today's trough scaled by θ and its volume, θ V_L A, is the same
     at every depth z > 0. Taylor (1995)'s constant-volume field applies unchanged: u_n = −c₁ r S, with S carrying θ,
     the only field with du_n/do + dS/dz = 0 that is zero over the axis. Intent decision 5's concern, that constant
     volume fails for θ < 1, holds only across the step at the surface.
   - With Oteo's coefficients, c₁ r = o/(z_i − z), so u_n = −o S/(z_i − z): the vectors point at the invert, (c₀/c₁) z₀
     = D/2 below the axis, where Fig. 13's lines from i₀ to the invert meet.
   - **It is garisenda's derivation, not Oteo's:** the paper gives no horizontal movement. The docstring and the method
     record say so, citing Taylor (1995), p. 125 for constant volume, and an assumption reads: "Horizontal movement is
     garisenda's: constant volume (Taylor 1995) applied to Oteo et al. (2003)'s settlement at depth, which gives none."
     The existing caveat goes with it: in sands, movement toward a point on the centerline may underestimate horizontal
     movement near the trough's edge (Mair & Taylor 1997, p. 2362).
   - No flag: it is a method's assumption, recorded like Mair's constant volume. TODO #31 still revisits horizontal
     movement across all methods.
5. **At the surface** (z ≤ 1 mm, θ = 1): the settlement is `transverse_surface_trough`'s with the k variant and the same
   k. The horizontal movement isn't: it points at the invert, z₀/z_i times the surface trough's, which points at the
   axis. Across the step it is 1/θ times the value just below, as settlement is. The docstring states both.
6. **Validity.**
   - **Depth:** the crown limit, as for Mair's: a point deeper than z₀ − D/2 + 1 mm, outside the bore, is `outside` and
     gets the trough at the crown with depth derivatives zero. Oteo states no limit; garisenda applies Bracegirdle et
     al. (1996)'s, and the flag's reason says so (the wording the linear method had). Rejected: the invert, where the
     width reaches zero, since beside the bore the trough is no longer the movement.
   - **θ:** outside 0.8 ≤ θ ≤ 1.0 (2003, Fig. 13) is an `outside` flag on every point, naming `depth_volume_ratio`, its
     value and the range. No `marginal` band: no source gives one.
   - **η:** outside 0.75 ≤ η ≤ 1.25 (2003, p. 59; 2014, p. 61) the same, naming `ground_parameter`.
   - **k:** no range checked, a warning as for the surface trough (SPEC §5.2): Oteo's 0.5–0.6 is "of the order of",
     from Madrid measurements, not a stated range (user, 2026-11-14; a flag for k may come later). Rejected for now:
     flagging outside 0.5–0.6, which would flag London's 0.5 boundary and every sand.
   - **Assumptions, not checked:** developed for Madrid's ground (Oteo et al. 2003, §4); Sagaseta & Oteo's width "for
     homogeneous ground without considerable influence of the fill (H_p ≤ 1–1.5 D)" (p. 59), which garisenda can't check
     without the ground profile; θ's choice isn't explained by the source.
   - Points inside the bore or above the surface still raise. k, η and θ that aren't positive and finite raise.
7. **The surface width formula is always positive for a buried tunnel:** 0.52 z₀/D − 0.21 > 0 for z₀/D > 0.404, and a
   tunnel's crown is below the surface (z₀ ≥ D/2). No check is needed beyond the tunnel's own.

### Sources
- **`oteo2003`:** Oteo Mazo, Rodríguez Ortiz & Mendaña Saavedra (2003), "Sobre los sistemas y parámetros geotécnicos de
  diseño en la ampliación del metro de Madrid", *Revista de Obras Públicas* 3429, pp. 49–67: Fig. 13, p. 61 (the trough
  at depth, θ 0.8–1.0); p. 59 (V_s ≈ 2.5 δ_max i; i/D = η (0.52 H/D − 0.21), η 0.75–1.25; i = α H, α ≈ 0.5–0.6; V_s as a
  percentage of the excavated section). Verified against the page scans on 2026-11-14.
- **`diezrubio_oteo2014`:** Díez Rubio & Oteo Mazo (2014), *ROP* 3557, pp. 55–68: p. 61 (i/D = η (0.52 H/D − 0.21),
  "Oteo y Sagaseta (1974)", H the axis depth, η 0.75 Quaternary to 1.25 *peñuelas* and gypsum); Fig. 10, p. 62 (Fig. 13
  reprinted, credited to Oteo 2003). Verified against the text layer on 2026-11-14.
- **`sagaseta_oteo1974`:** the original of the width formula. 🔬 not read; cited through the two above (SPEC §2.1).
- **`oteo1999`:** the Madrid Model, WTC '99. 🔬 not found free; not cited for any equation.
- **`bracegirdle1996`:** p. 660, the crown limit, already verified.

### Acceptance criteria
Golden values are hand calculations from Fig. 13 as printed (δ_z,max = δ₀,max (2H + D)/(2H + D − 2z) θ,
i_z = i₀ (1 − 2z/(2H + D)), δ₀,max = V_L A/(√(2π) i₀)), worked as in criterion 1. The equations are closed form,
so the tolerance is 1e-9 relative plus half a unit in the 8th figure printed.

Common inputs: a tunnel along x, axis depth z₀ = H = 20 m, D = 6 m, V_L = 1 %, θ = 0.9. A = 28.274334 m²,
V_L A = 0.28274334 m²/m. For k = 0.5: i₀ = 10 m, δ₀,max = 0.011279827 m. For η = 1.0: i₀ = 6 (0.52 · 20/6 − 0.21)
= 9.14 m, δ₀,max = 0.012341168 m.

1. **Settlement at depth, k variant** (`oteo_trough_width(trough_width_parameter=0.5, depth_volume_ratio=0.9)`):

   | o (m) | z (m) | i_z (m) | S (m) |
   |---|---|---|---|
   | 0 | 10 | 5.6521739 | 0.017960956 |
   | 5 | 10 | 5.6521739 | 0.012145128 |
   | 0 | 17 (crown) | 2.6086957 | 0.038915404 |
   | 5 | 17 (crown) | 2.6086957 | 0.0062002189 |
   | 10 | 16 | 3.0434783 | 0.00015096312 |

   e.g. z = 10: i = 10 (1 − 20/46) = 5.6521739; δ = 0.011279827 · 46/26 · 0.9 = 0.017960956; at o = 5,
   × exp(−25/(2 · 5.6521739²)) = 0.012145128.
2. **Settlement at depth, η variant** (`oteo_sagaseta_trough_width(ground_parameter=1.0, depth_volume_ratio=0.9)`): at z
   = 10, i = 9.14 · 26/46 = 5.1660870 and S = 0.019650936 (o = 0), 0.012301948 (o = 5); at z = 17, i = 2.3843478 and S =
   0.042577028 (o = 0), 0.0047236910 (o = 5).
3. **The step at the surface:** with θ = 0.9 and k = 0.5, at z = 0 the settlement equals `transverse_surface_trough`'s
   with k = 0.5 to 1e-12 relative (0.011279827 at o = 0, 0.0099544126 at o = 5), and so does every settlement
   derivative; u_n at o = 5 is −5 · 0.0099544126/23 = −0.0021640027, not the surface trough's −0.0024886032. At z = 2
   mm, i = 9.9991304, S = 0.010152727 (o = 0) and 0.0089595556 (o = 5), and u_n = −0.0019478989 (o = 5). At z = 0.5 mm,
   θ = 1.
4. **Volume:** at z = 0, 5, 10 and 17 m, the numerical integral of S over o (±10 i) is V_L A = 0.28274334 at z = 0 and θ
   V_L A = 0.25446900 below, to 1e-9 relative.
5. **The width reaches zero at the invert:** `TroughWidth.at` for Oteo's methods gives i = 0 at z = z₀ + D/2 and i₀ at z
   = 0, and (c₀, c₁) = (i₀ D/(2 z₀ z_i), i₀/z_i): for k = 0.5, (0.065217391, 0.43478261).
6. **Horizontal movement:** u_n = −o S/(z_i − z), z_i = 23 m, for k = 0.5: −0.0046712030 at (o, z) = (5, 10);
   −0.0051668491 at (5, 17); −0.00021566160 at (10, 16); for η = 1.0, −0.0047315186 at (5, 10). Zero over the axis.
   Constant volume: du_n/do + dS/dz = 0 from the exact derivatives at z = 5 and 12 m, o = ±3 and ±8 m, to 1e-12 of S/i.
7. **Derivatives:** the gradient, Hessian and third derivative of settlement and horizontal movement match central
   finite differences of the same field at points at z = 5 and 12 m, o = ±3 and ±8 m, on the existing tolerance of the
   trough's tests; they are θ times today's trough's with the same (c₀, c₁).
8. **Segments at any angle and changing depth:** on a level segment at z = 10 m at 45° to the tunnel, the settlement at
   the point with |o| = 5√2 is 0.0082124878, and the critical distances are exactly where o = 0, ±i, ±√3 i, ±0.74196378
   i and ±2.3344142 i (i = 5.6521739), as for Mair's. On a segment from (−10, −10, 4) to (10, 10, 16), `evaluate` gives
   S = 0.017960956 and u_n = 0 at its midpoint (o = 0, z = 10), and S = 0.00015096312 and u_n = −0.00021566160 at its
   end (o = 10, z = 16); its critical distances are each a zero of one of the eight functions to 1e-9 m.
9. **Superposition:** two Oteo troughs, and an Oteo and a Mair trough, superpose with sums of their fields, as two Mair
   troughs do.
10. **The checks work:** `check_continuous_pipe`, `check_jointed_pipe` and `check_building` on Oteo's trough at z = 10 m
    (level, perpendicular and at 45°) give every check a value, with the figures drawn.
11. **No horizontal flag:** Oteo's trough has no flag about horizontal movement; the derivation is in its method record
    and assumptions (criterion 14).
12. **Validity:** below the crown, a point at z = 19 m, o = 5 m gets the crown's value (0.0062002189), depth derivatives
    exactly zero, verdict `outside`, and the flag says the limit is applied to Oteo's method by garisenda. θ = 0.8 and
    1.0 are `within`; 0.79 and 1.01 `outside` at every point, naming `depth_volume_ratio`; likewise η = 0.75, 1.25
    within and 0.74, 1.26 outside, naming `ground_parameter`. k = 0.4 is `within` with the unchecked-range warning. A
    point inside the bore raises.
13. **Missing and bad judgments:** a missing `trough_width_parameter`, `ground_parameter` or `depth_volume_ratio` is a
    `TypeError` naming it and how to set it; zero, negative, infinite or NaN values raise `ValueError`.
14. **Recorded:** the result's inputs hold `trough_width` (the method's name), the method's own inputs (k or η, and θ)
    as design judgments, and the method record cites Oteo et al. (2003), Fig. 13, and for the η variant Sagaseta & Oteo
    (1974) through Oteo et al. (2003) and Díez Rubio & Oteo (2014). The assumptions include Madrid's ground, the step at
    the surface, √(2π) for 2.5 and the horizontal movement as garisenda's derivation. `tests/test_published_text.py`
    passes.
15. **Sweep:** `gs.sweep` over `trough_width_parameter` and over `depth_volume_ratio` with `oteo_trough_width` records
    each value as used.
16. **Removed:** `gs.sources.linear_trough_width` doesn't exist; no file in `src/`, `docs/site/` or `tests/` names it;
    the docs build is strict-clean.

## Plan

Spec amendment (plan review, 2026-11-14): the tests that check assessments against merged hand values (M2 (b), M3 (a),
M3 (b), M4 (a), the profile, superposition, critical-distance and extent cases) keep them, on a test-only width built in
`tests/doubles.py` (step 5) as `gs.sources.TroughWidth(...)` with (c₀, c₁) = (0, k), named as a test double. They check
the assessments, not the width. Replaces the spec's "Tests" bullet. Oteo's methods get their own tests (criteria 1–15).

Sessions: steps 1–4 Opus, 5–7 Sonnet (new session), 8 Opus (new session).

### 1. `oteo-trough-width: resolve TroughWidth against the tunnel` (Opus)
A refactor, no behavior change; `linear_trough_width` stays until step 7.
- `src/garisenda/sources/_trough_width.py`: `TroughWidth` drops `surface_coefficient` and `rate`; gets a field
  `resolve: Callable[[float, float], tuple[float, float]]` ((z₀, D) → (c₀, c₁); public so a test double can build one),
  `coefficients(*, axis_depth, diameter)`, `at(*, depth, axis_depth, diameter)`, `depth_volume_ratio: float` (1 for
  Mair's and linear), `range_flags: tuple[tuple[str, str], ...]` ((reason, limit), empty for both), and
  `crown_limit_by_garisenda: bool` (replaces the `LINEAR_NAME` check). Docstrings updated.
- `src/garisenda/sources/_transverse_trough.py`: `transverse_trough` resolves (c₀, c₁) once and stores them on
  `TransverseTrough` (`width_coefficients`); `width_at`, `_movement` use them; the crown flag's wording keys on
  `crown_limit_by_garisenda`.
- Tests: `tests/sources/test_trough_width.py` (new signatures, `coefficients` for Mair (0.175, 0.325)); anything else
  reading `.rate` or `.at(..., axis_depth=)`.

### 2. `oteo-trough-width: add Oteo's trough width at depth` (Opus)
- `_trough_width.py`: `oteo_trough_width(*, trough_width_parameter, depth_volume_ratio)` and
  `oteo_sagaseta_trough_width(*, ground_parameter, depth_volume_ratio)` with `@judgments`, `record()` for each input
  (design judgment, dimensionless, "read as SI"), positive-finite checks raising `ValueError`; `resolve` per spec
  decision 2 (i₀ = k z₀ or η D (0.52 z₀/D − 0.21), z_i = z₀ + D/2, c₁ = i₀/z_i, c₀ = i₀ D/(2 z₀ z_i)); names, equations,
  sources (Oteo et al. 2003, Fig. 13 p. 61 and p. 59; Díez Rubio & Oteo 2014, p. 61 for η) as in the spec.
- `_transverse_trough.py`, `_movement`: θ(z) = 1 where depth ≤ `DEPTH_TOLERANCE`, else `depth_volume_ratio`,
  multiplied into `gauss` (so settlement, u_n and every derivative carry it).
- `src/garisenda/sources/__init__.py`: export both; `docs/site/reference/sources.md` lists them (a test checks every
  public name has a reference entry).
- Tests, new `tests/sources/test_oteo_trough_width.py`: criteria 1, 2 (golden tables), 3 (step: z = 0 vs
  `transverse_surface_trough` on displacement[:, 2] and gradient[:, :, :2]; u_n −0.0021640027; z = 2 mm and 0.5 mm),
  4 (volume by the trapezoid rule by hand over ±10 i: `np.trapz` is gone from numpy 2.4), 5 (`at` and
  `coefficients`), 6 (u_n goldens, zero over the axis, du_n/do + dS/dz = 0), 7 (gradient/Hessian/third vs central
  differences, and θ × the same-(c₀, c₁) field), 8 (45° level segment and the changing-depth segment, `evaluate` and
  `critical_distances`), 13 (missing → `TypeError` naming it; 0, −1, inf, nan → `ValueError`), 15
  (`tests/test_sweep.py`: sweeps over `trough_width_parameter` and `depth_volume_ratio` replace the linear k sweep).
  Goldens via a `golden()` helper (tolerance 1e-9 + half a unit in the 8th figure).

### 3. `oteo-trough-width: flag Oteo's ranges and record its assumptions` (Opus)
- `_trough_width.py`: θ outside 0.8–1.0 and η outside 0.75–1.25 fill `range_flags`, naming the argument, its value and
  the range; Oteo's methods set `crown_limit_by_garisenda=True`. Assumptions: Madrid's ground; Sagaseta & Oteo's
  homogeneous ground with fill H_p ≤ 1–1.5 D (η variant); θ's choice unexplained; the step at the surface (Fig. 13
  as printed scales the surface too); √(2π) for 2.5; horizontal movement as garisenda's derivation (spec decision 4's
  wording) with the sands caveat; no range checked for k (k variant).
- `_transverse_trough.py`: `_movement` adds one `outside` flag per range flag on every point; `BELOW_CROWN` wording
  generalized ("applied to Oteo et al. (2003)'s method by garisenda"); trough-level `ASSUMPTIONS` reworded so volume and
  constant volume hold for every method (V_L A at the surface, θ V_L A below); `HOW`, `transverse_trough` docstring
  (equations, (c₀, c₁) for each method, the step, the invert, validity, sources) name Mair's and Oteo's methods.
- Tests in `test_oteo_trough_width.py`: 11 (no flag mentions horizontal movement), 12 (z = 19 m, o = 5 m: 0.0062002189,
  depth derivatives exactly 0, `outside`, flag reason names garisenda; θ 0.8/1.0 within, 0.79/1.01 outside on every
  point naming `depth_volume_ratio`; η 0.75/1.25 vs 0.74/1.26 naming `ground_parameter`; k = 0.4 `within` with the
  "No validity range is checked for k" assumption; inside the bore raises), 14 (inputs, method record, assumptions);
  `tests/test_published_text.py` passes.

### 4. `oteo-trough-width: test Oteo's trough in superposition and the checks` (Opus)
Tests only.
- `tests/sources/test_superposition.py`: criterion 9, Oteo + Oteo and Oteo + Mair sum their fields.
- `tests/sources/test_oteo_trough_width.py` (or the checks' own files): criterion 10, `check_continuous_pipe`,
  `check_jointed_pipe`, `check_building` on Oteo's trough at z = 10 m, level, perpendicular and at 45°: every check has
  a value, figures drawn (gid panels present, `rcParams` unchanged).

### 5. `oteo-trough-width: move the tests to a test-only linear width` (Sonnet)
- `tests/doubles.py` (amended at build: a function in `conftest.py` can't be imported under
  `--import-mode=importlib`, so `pyproject.toml` gets `pythonpath = ["tests"]`): `linear_width_double(k)`, a
  `gs.sources.TroughWidth` with `resolve=lambda z0, D: (0.0, k)`, `depth_volume_ratio=1.0`, no range flags,
  `crown_limit_by_garisenda=True`, name `"test double: i = k (z0 - z)"`, its `trough_width_parameter` input recorded
  via `record()`. The property tests' widths draw Mair's, Oteo's two and the double; the linear method's property at
  the surface becomes Oteo's (settlement and its in-plane derivatives equal the surface trough's for any k and θ).
- Every test naming `linear_trough_width` uses it instead, with no golden changed (`grep -rln linear_trough_width
  tests`): `test_sweep.py`, `sources/{test_critical,test_trough_extent,test_transverse_trough,test_trough_width,
  test_transverse_trough_properties,test_superposition}.py`, `plot/{test_cross_section,conftest}.py`,
  `profile/test_movement_profile.py`, `buildings/*`, `utilities/*`. Tests of the linear method itself (its records,
  `test_linear_at_the_surface_is_m1`, "only the linear flag says…") are deleted; criteria 3, 12 and 14 cover Oteo's.

### 6. `oteo-trough-width: move the docs site to Mair's and Oteo's methods` (Sonnet)
- `docs/site/examples/below-the-surface.py` and `guides/below-the-surface.md`: Oteo's two methods replace the linear
  one (wording from the docstrings of steps 2–3: θ, the step at the surface, the invert, the flags); the k sweep sweeps
  `oteo_trough_width`'s `trough_width_parameter`.
- `examples/{cross-section,jointed-pipes,profile,buildings,continuous-pipes}.py`: Mair's method, or Oteo's where the
  page's text depends on a k; prose quoting their numbers updated.
- `docs/site/reference/sources.md`: lists `oteo_trough_width`, `oteo_sagaseta_trough_width` (added in step 2); the
  linear one goes in step 7, with the function, since every public name needs an entry.
- `src/garisenda/presets.py` (added at build): the pullout caveat's worked example names Mair's width (i = 9.35 m),
  not the linear one; its "about a third" holds (0.73 mm against 2.38 mm).
- Strict docs build clean.

### 7. `oteo-trough-width: remove linear_trough_width` (Sonnet)
- `_trough_width.py`: `linear_trough_width`, `LINEAR_NAME`, `LINEAR_SOURCE`, `LINEAR_EQUATIONS`, `LINEAR_ASSUMPTIONS`
  removed; `_transverse.py` docstring: at z = 0, `oteo_trough_width`'s settlement equals this trough with the same k,
  its horizontal movement doesn't; `__init__.py`.
- Test, criterion 16: `gs.sources` has no `linear_trough_width`, and `grep` finds it in no file in `src/`, `docs/site/`
  or `tests/` (except this test's own string).

### 8. `oteo-trough-width: close out` (Opus)
- `CHANGELOG.md` Unreleased: Added the two Oteo methods; Removed `linear_trough_width`; Changed `TroughWidth`'s
  attributes (`coefficients`, `at`'s `diameter`, `depth_volume_ratio`; `surface_coefficient`, `rate` gone).
- `STATUS.md`; `SPEC.md` re-checked against what shipped (§2.5, §3, §5.2, §13 Q2); `docs/TODO.md` #31's "Today".
- Look at the below-the-surface guide's figures against the spec. Full CI, Python 3.13 and 3.14, lowest-direct, strict
  docs build. Merge `--no-ff` after approval.

### Criteria → tests
| Criterion | Step | Where |
|---|---|---|
| 1–8, 13 | 2 | `tests/sources/test_oteo_trough_width.py` |
| 15 | 2 | `tests/test_sweep.py` |
| 11, 12, 14 | 3 | `test_oteo_trough_width.py`, `tests/test_published_text.py` |
| 9 | 4 | `tests/sources/test_superposition.py` |
| 10 | 4 | `test_oteo_trough_width.py` |
| 16 | 7 | `test_oteo_trough_width.py`, strict docs build |
