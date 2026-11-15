# horizontal-movement: horizontal movement as a choice of its own, across every source

## Intent

### Goal
Every source states where its horizontal movement comes from, and where practice offers more than one way to get it,
the caller chooses it as a named method: required, keyword-only, no default (SPEC §2.3, §4). A source that gives no
horizontal movement is handled end to end: the profile, superposition, every check and every figure report it as not
given and flag it, never as zero (SPEC §10).

### Why
- **The checks depend on it.** A continuous pipe's axial strain, a jointed pipe's pull-out and a building's horizontal
  strain all come from the movement along the asset, `along` in the profile (SPEC §3, §7). Combined strain and the
  building's total strains carry it into the governing results.
- **Each source handles it differently today, and the caller can't choose:**
  - `transverse_surface_trough`: toward the axis, u_n = −(o/z₀) S, after O'Reilly & New (1982), unverified (TODO #2).
  - `transverse_trough` with `mair_trough_width()`: constant volume (Taylor 1995), toward a point 0.175 z₀/0.325 below
    the axis, 0.65 of the surface trough's at the surface for the same k (M2 (b)).
  - `transverse_trough` with Oteo's widths: constant volume, toward the invert, derived by garisenda since Oteo et al.
    (2003) give none. It holds below the surface, where θ is constant; the step in volume at the surface breaks it.
  - `loganathan_poulos`: Eq. 12, as published, from a field whose volume isn't constant (ν < 0.5, and a ground loss that
    decays away from the tunnel). It is part of one elastic solution, not a choice.
- **The sources disagree.** Bracegirdle et al. (1996)'s Eq. 3, movement toward the axis with Mair's width, gives 1.54
  times garisenda's constant-volume field at the surface and about 4.6 times at the crown for z₀ = 20 m, D = 6 m (TODO
  #4). In sands, movement toward the axis may underestimate it near the trough's edge (Mair & Taylor 1997, TODO #3).
  garisenda doesn't pick between methods silently (SPEC §2.3), yet today the width method picks the horizontal one.
- **Before M5.** Adding a required argument changes every call; it is cheaper before real geometry multiplies the
  calls, the docs and the examples.

### Constraints
- **SPEC §2.3, §4:** a method chosen from several is a required, keyword-only judgment with no default, every one a
  published method or garisenda's stated derivation, recorded on the result by name.
- **SPEC §2.1, §2.2:** each method cites its source by equation and page, verified against the source; one not yet
  verified (O'Reilly & New's, TODO #2) says so, as today.
- **SPEC §3:** the source interface stays: displacement and exact derivatives, with derivatives that are zero returned
  as exact zeros. "Not given" must be distinguishable from zero.
- **SPEC §5, §10:** not given is flagged and reported, never filled; a check that needs it is undetermined (NaN,
  `passes` NA), never a pass.
- **TODO #26, before the build:** `buildings/_check.py` and `utilities/_jointed_pipe.py` import private helpers from
  `utilities/_continuous_pipe.py`; they move to a shared private module first, a refactor commit of its own.
- **CLAUDE.md:** test sources on oblique segments and segments that change depth; the dependency floors.

### Out of scope
- **Bracegirdle et al.'s Eq. 3 as a method:** waits on a clean copy of the paper (TODO #4). The API leaves room for it.
- **A granular-specific method, and why toward the axis underestimates in sands:** TODO #3, SPEC §13 Q2.
- **The longitudinal trough and face passage**, where axial strain is most likely to break the perpendicular bound: M6
  (TODO #10).
- **Horizontal movement given as data** (a numerical model, survey): later, with splines (SPEC §3).
- **New width methods or new sources.**

### SPEC sections touched
- **§3:** the horizontal movement method as a source's argument where there is a choice; what "not given" means in the
  source interface, the profile and superposition; the trough-at-depth and surface-trough paragraphs.
- **§4:** the judgments table gains the horizontal movement method.
- **§7:** what axial strain, pull-out and combined strain do when horizontal movement isn't given; the building check's
  horizontal strain likewise (§8.3 or the buildings guide).
- **§9:** the cross-section's horizontal panel when there is none.
- **§10:** "not given" as a case of never filling missing data.
- Docs: the sources and utilities guides, the examples, `CHANGELOG.md` (a changed signature). TODO #31 resolved and
  deleted; #10's perpendicular-bound note updated.

### Decisions (intent review, 2026-11-15)
All six proposals agreed by the user.

1. **A separate named method on the Gaussian troughs, not on Loganathan & Poulos.** `transverse_trough(...,
   horizontal_movement=gs.sources.constant_volume())` and `transverse_surface_trough(...,
   horizontal_movement=gs.sources.toward_axis())`, each required. Loganathan & Poulos's Eq. 12 comes with the solution
   and takes no argument: splitting it would pair an elastic field with a horizontal movement it wasn't derived with.
   The alternative, keeping horizontal movement tied to the width method and only documenting it, leaves the choice
   hidden (SPEC §2.3).
2. **Which methods per source, in this unit.** Surface trough: toward the axis (O'Reilly & New). Trough at depth:
   constant volume (Taylor 1995), for any width method. Toward the axis at depth is Eq. 3's reading and waits on #4, so
   `transverse_trough` has one method for now; the argument is still required, so adding Eq. 3 later changes no call.
   Constant volume can't apply to the surface trough, which has no depth derivative.
3. **"None" as a choice.** `horizontal_movement=None` gives no horizontal movement: a user who doesn't trust a
   derivation (Oteo's, which the paper doesn't give) can still run the vertical checks. The along components come back
   as NaN with their derivatives, flagged; the lateral ones aren't affected. Alternative: no `None`, and "not given"
   only for future data sources.
4. **Superposition gives horizontal movement only if every source does.** NaN plus a value is NaN, flagged on the
   stations where it applies; never the partial sum, which would understate it.
5. **Checks without it:** axial strain, pull-out and combined strain are undetermined and flagged, with bending,
   rotation and radius still checked; the building's horizontal strain is undetermined, so its total strains and
   damage category are too, while Δ/L is still reported. Alternative for buildings: Δ/L alone with ε_h = 0, flagged,
   rejected because it fills missing data.
6. **The perpendicular bound (TODO #10) per method:** extend the Continuous pipes guide's check, one source at a time,
   to the surface trough's toward-the-axis movement and to Loganathan & Poulos; if it fails for one, say so in the
   guide and in #10, not here.
