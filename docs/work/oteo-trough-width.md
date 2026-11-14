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
