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

## Spec

The feature's rules live in SPEC §3, §4, §7, §9 and §10 and in the docstrings; this section says what changes and how
it's tested. Decisions 1–6 were settled on 2026-11-26 (all as proposed; for 6, each tunnel's own trough is
still drawn), and SPEC.md updated with them (list under "Changes").

### Changes
- **`gs.sources`:** two horizontal movement methods, `constant_volume()` and `toward_axis()`, instances of a new
  `gs.sources.HorizontalMovement` (name, equations, source, assumptions), made only by those functions, as
  `TroughWidth` is.
- **`transverse_trough(tunnel, *, volume_loss, trough_width, horizontal_movement)`:** `horizontal_movement` is required,
  keyword-only, no default: `constant_volume()` or `None`. With `constant_volume()` the field is today's,
  u_n = −c₁ r S, for every width method.
- **`transverse_surface_trough(tunnel, *, volume_loss, trough_width_parameter, horizontal_movement)`:** likewise,
  `toward_axis()` or `None`. With `toward_axis()` the field is today's, u_n = −(o/z₀) S.
- **`loganathan_poulos`:** no change to its signature; its docstring says its horizontal movement (Eq. 12) comes with
  the solution and isn't a choice.
- **`Movement` (the source interface):** two new fields, `horizontal_given` and `horizontal_directions` (decision 1).
  Where horizontal movement isn't given, the x and y rows of the displacement and of every derivative are NaN.
- **One projection helper** in `sources/_movement.py` resolves a `Movement` onto a direction e with derivatives along
  a, used by the profile, the root-finding (`sources/_critical.py`), the checks' own evaluations
  (`utilities/_continuous_pipe.py`) and the cross-section: no consumer projects the arrays itself any more.
- **`Superposition.evaluate`:** horizontal movement is given at a point only where every source gives it (intent
  decision 4); `horizontal_directions` is the union of its sources'.
- **Root-finding** (`find_critical_distances`, the checks' peaks, the jointed pipe's worst joint) searches only the
  functions that are given, and sets its scales from given values only.
- **`movement_profile`:** a column whose direction isn't given is NaN, with its derivatives (decision 2).
- **`check_continuous_pipe`, `check_jointed_pipe`, `check_building`:** checks that need a missing value are
  undetermined (NaN, `passes` NA), never a pass (intent decision 5; decision 4 here).
- **Figures:** `gs.plot.profile` and `gs.plot.cross_section` say "not given" in a panel whose quantity isn't given,
  instead of drawing nothing silently (decision 6).
- **SPEC.md:** §3, the source interface (what "not given" is, `horizontal_given` and `horizontal_directions`), the
  profile (NaN columns), the trough-at-depth and surface-trough paragraphs (the `horizontal_movement` argument),
  Loganathan & Poulos (no argument, why) and superposition (intent decision 4); §4, "horizontal movement method" in
  the design judgment row; §7, undetermined checks when horizontal movement isn't given; §8.3's building bullet or the
  check's docstring for the building's horizontal strain; §9, the "not given" note in panels; §10, a bullet: data a
  source doesn't give is NaN and flagged, never zero.
- **Docs:** every example passes the method explicitly; the Below the surface guide's horizontal movement section
  becomes a choice (the two methods, `None`, and Bracegirdle et al.'s Eq. 3 not offered yet, with why); Getting started
  explains the argument where the surface trough is first used; the Continuous pipes guide's "A perpendicular pipe
  bounds an oblique one" covers each method (decision 7); `CHANGELOG.md` under Changed.
- **TODO.md, at close-out:** #31 deleted (into SPEC); #26's refactor bullet deleted once done; #4's Eq. 3 bullet says
  it would be a `horizontal_movement` method for `transverse_trough`; #10's "Shown for one trough" names the methods
  covered.

### Decisions
1. **"Not given" in the source interface: NaN rows, a flag per point, and the directions it lies in.** `Movement`
   gains `horizontal_given` (bool, shape (N,)) and `horizontal_directions` (float, shape (K, 3)): the unit plan
   directions along which the field's horizontal movement lies wherever it isn't given. A transverse source's
   horizontal movement is along its tunnel's normal n by its own assumption (a transverse section, nothing along the
   tunnel), so `toward_axis`, `constant_volume` and `None` all give K = 1, (n_x, n_y, 0); a superposition stacks its
   sources'. A future source whose horizontal movement can point anywhere gives (1, 0, 0) and (0, 1, 0).
   - **Why the directions are needed:** without them, every horizontal component would be lost, the lateral one too,
     so a perpendicular pipe's resultant curvature (and so its bending check) would be undetermined, contrary to intent
     decision 5. With them, u·e at a point that lacks horizontal movement is e_z times the depth row's value where
     |e·d| ≤ 1e-10 for every listed direction d (the tolerance `critical_distances` already uses for
     perpendicularity), and NaN otherwise. That is exact, not filled: the missing part contributes (e·n) u_n = 0.
   - **Why NaN in the arrays, not zero with a mask:** any consumer that reads `displacement` directly, as the
     cross-section does, gets NaN, never a zero that looks like a value (SPEC §10).
   - Alternative: a per-point projector (N, 3, 3) onto the missing subspace. Equivalent for every source so far and
     heavier; rejected for now.
2. **Which profile columns are NaN depends on the asset's orientation, not only "along".** This refines intent
   decisions 3 and 5, which hold as written for a level asset crossing the tunnel square, the docs' case. With a
   transverse source lacking horizontal movement:

   | Asset | `along` and its strains | `vertical` and its slope, curvature | `lateral` and its slope, curvature |
   |---|---|---|---|
   | Level, perpendicular to the tunnel | NaN | given | given (zero) |
   | Level, oblique | NaN | given | NaN |
   | Level, parallel | given (zero) | given | NaN |
   | Perpendicular, changing depth | NaN | NaN | given (zero) |

   On an asset that changes depth, v = l × a has a horizontal part along n, so its vertical displacement includes
   −sin α u_n: a pipe on a grade has no determined bending with `None`. The docs say so. A building's wall is level,
   so only its along columns are affected.
3. **The flag comes from the source, verdict `"within"`.** A source made with `horizontal_movement=None` flags every
   point it evaluates: "Horizontal movement not given (horizontal_movement=None): …; profile values that depend on it
   are NaN, and checks that need them are not determined". In a superposition the flag is named for its source
   (`Flag.source`), so only the source that lacks it is named. The verdict stays `"within"`: it isn't a validity limit
   (as for an unchecked range, SPEC §5.2). Alternative: the profile flags only the stations whose columns are NaN;
   rejected because with today's sources that is every station except on a parallel asset, and the source is what
   knows why.
4. **A check is undetermined if any station in its range lacks a value it needs,** not only when all do: the extreme
   over the rest could miss the peak. The test is on the analytical columns, so the discrete values' NaN near an end
   (SPEC §7) doesn't make a check undetermined, and the ends flag keeps covering only those stations, not the ones
   NaN because horizontal movement isn't given. Each check adds one flag naming the checks that aren't determined and
   why.
   - Continuous pipe: `axial_tension`, `axial_compression`, `tensile_strain`, `compressive_strain` undetermined where
     axial strain isn't given; `bending` and `radius_of_curvature` where the resultant curvature isn't (decision 2).
   - Jointed pipe: `joint_pullout` and its barrel's axial checks where axial movement isn't given, the outer opening
     and the largest closure NaN; `joint_rotation` where the resultant rotation isn't.
   - Building: each zone's `horizontal_strain`, `total_bending_strain`, `total_diagonal_strain` and `tensile_strain`
     are NaN, `governed_by`, `category`, `label` and `severity` NA; every zone check and `damage_category` is NaN with
     `passes` NA. Stage 1, the zones, Δ, Δ/L and the beam's bending and diagonal strains are unchanged. A NaN strain
     never reaches `DamageCategories.category`, which would put it in the last band.
5. **The methods as named objects.** `constant_volume()` is named `"constant volume (Taylor 1995)"` and
   `toward_axis()` `"toward the axis (O'Reilly & New 1982)"`, recorded through `record_method()` as
   `horizontal_movement`. `None` is recorded as `"none"`, kind design judgment, given as `"none"`, as
   `acceptable_category=None` is; `Sourced(None, source=...)` keeps its source. Each source states which methods it
   accepts; another method is a `TypeError` that lists them, and for the surface trough given `constant_volume()` it
   says why: constant volume needs the trough's change with depth, so use `toward_axis()` or `transverse_trough`.
   - **Method records:** horizontal movement becomes its own `MethodRecord` on the source (equation and source),
     split out of the trough's; with Oteo's widths, its source says it is garisenda's derivation (as today's
     assumptions do). With `None` there is no horizontal movement record, and an assumption says it isn't given.
   - The constant-volume and toward-the-axis assumptions move from the sources' `ASSUMPTIONS` to the methods'.
6. **Figures say "not given" where a quantity isn't.** In `gs.plot.profile`, a panel whose quantity is NaN because it
   isn't given (horizontal movement, axial strain, combined strain; a building's horizontal strain and tensile strain
   by zone) draws no line and carries a note, "Not given: <source>'s horizontal movement" or "Not determined:
   horizontal movement not given", with `gid` `not_given:<panel>`. In `gs.plot.cross_section`, the horizontal panel
   draws no combined trough and says so; each tunnel's own trough is still drawn where that tunnel gives it, since it
   is its own value, not a partial sum. Alternative: leave such a tunnel's trough out too, so the panel shows nothing
   that could be read as the combined movement.
7. **The perpendicular bound, per method (intent decision 6).** For any transverse source and a straight, level pipe
   at plan angle θ, along, vertical and lateral derivatives scale as sin²θ, sin²θ and sin²θ cos θ of the section's
   derivatives along n, so the bound reduces to one inequality per source: the resultant curvature
   sin²θ √(S''² + cos²θ u_n''²) and the combined strain never exceed the square crossing's peaks. It is checked
   numerically for `toward_axis()` and for Loganathan & Poulos, as it was for `constant_volume()`. If one fails, the
   guide and TODO #10 say for which, and this unit doesn't change the checks.
8. **Settled by the intent, restated for the tests:** `transverse_trough` offers only `constant_volume()` for now, and
   adding Eq. 3 later changes no call; the argument is required for both troughs even where one method is offered;
   Loganathan & Poulos superposes only with its own kind, which always gives horizontal movement, so a superposition
   with `None` is always of Gaussian troughs.

### Sources
No new equation or citation: each method's equation is today's, under its own `MethodRecord`.
- **taylor1995:** Taylor (1995), p. 125, the constant-volume direction of movement toward a point 0.175 z₀/0.325 below
  the axis. Verified 2026-11-04 (M2 (b), `docs/reference/sources.md`).
- **mair_taylor1997:** Mair & Taylor (1997), p. 2362, 65 % of the movement toward the axis at the surface; horizontal
  movement in sands. Verified 2026-11-04.
- **oreilly_new1982:** O'Reilly & New (1982), horizontal movement toward the axis. 🔬 not yet verified (TODO #2); the
  method says so, as today.
- **loganathan_poulos1998:** Loganathan & Poulos (1998), Eq. 12, p. 850. Verified 2026-11-14.
- **oteo2003:** Oteo et al. (2003) give no horizontal movement; `constant_volume()` with their widths is garisenda's
  derivation, stated in the docstring.

### Acceptance criteria
Golden case G: an idealized tunnel z₀ = 20 m, D = 6 m, V_L = 1 %; the surface trough with k = 0.5 has i = 10 m,
A = π·6²/4 = 28.274 m², S_max = V_L A/(√(2π) i) = 11.280 mm; at o = ±i, |dS/do| = S_max e^(−1/2)/i = 6.8416 × 10⁻⁴; at
o = 0, d²S/do² = −S_max/i² = −1.1280 × 10⁻⁴ 1/m. Hand values to 5 figures, compared at 0.5 % plus half a unit in the
last digit.

1. **Required:** `transverse_trough` and `transverse_surface_trough` without `horizontal_movement` raise `TypeError`
   naming it, saying what it depends on and how to write each choice; passed by position, it is refused (keyword-only).
2. **Accepted methods:** `transverse_trough` accepts `constant_volume()` and `None`, and refuses `toward_axis()` with a
   `TypeError` listing what it accepts; `transverse_surface_trough` accepts `toward_axis()` and `None`, and refuses
   `constant_volume()` with the reason (decision 5); a non-method (a string, a number) is a `TypeError`. A
   `Sourced(method, source=...)` and a `Sourced(None, source=...)` keep their source on the input record.
3. **Unchanged with the method:** for every width method and for the surface trough, `evaluate()` with the method
   equals today's field exactly (every array, `rtol=0`, `atol=0`), so every existing golden value passes unchanged, and
   Loganathan & Poulos's results are unchanged. Inputs record `horizontal_movement` by name; the method's
   `MethodRecord` and assumptions are on the result (decision 5).
4. **The source without it:** with `horizontal_movement=None`, the x and y rows of `displacement`, `gradient`,
   `hessian` and `third_derivative` are NaN at every point; the depth rows equal the method's exactly;
   `horizontal_given` is all False; `horizontal_directions` is (n_x, n_y, 0); one `"within"` flag covers every point;
   the verdicts are unchanged. Same for `transverse_trough` with each width method.
5. **Profile, level and square (G, surface trough, `None`, a utility at depth 0, from −30 to +30 m):** `along`,
   `along_strain` and `along_strain_gradient` are NaN at every station; `vertical` peaks at 11.280 mm at o = 0,
   |`vertical_slope`| is 6.8416 × 10⁻⁴ at o = ±i and `vertical_curvature` −1.1280 × 10⁻⁴ 1/m at o = 0; `lateral` and
   its derivatives are exactly 0. The same for `transverse_trough` at depth 2 m, against its `constant_volume()`
   profile's vertical columns (equal to `rtol=1e-12`).
6. **Profile, other orientations (decision 2's table):** level at 45° in plan: along and lateral columns NaN, vertical
   columns equal to the method's; level and parallel to the tunnel at offset 5 m: `along` columns exactly 0, lateral
   columns NaN; perpendicular, from depth 2 m to 4 m over 60 m: along and vertical columns NaN, lateral columns 0.
   Each with `constant_volume()`'s profile as the comparison where given.
7. **Superposition:** twin parallel troughs, one with `None`: at every point x and y rows NaN, `horizontal_given`
   False, `horizontal_directions` both normals; vertical given and equal to the sum of the two vertical fields; the
   flag is named for the `None` source only. Both with methods: unchanged from today, exactly. Two non-parallel
   tunnels both with `None`: a level pipe square to one has lateral columns NaN.
8. **Root-finding:** for a `None` source and for the superposition of 7, critical distances along every asset of 5–7
   are found without NaN, RuntimeWarning or extra roots: on a level, square pipe, the surface trough's are exactly
   0, ±i and ±√3 i in offset, as today; the superposition's are the
   zeros of its given derivatives, equal to those found for the same troughs with methods for the vertical functions,
   within 1e-9 m. The continuous pipe's added peaks and the jointed pipe's worst joints likewise use only given
   functions.
9. **Continuous pipe (G, `transverse_trough` at 2 m with `None`, a square pipe, every limit given):** `axial_tension`,
   `axial_compression`, `tensile_strain` and `compressive_strain` have `value` and `utilization` NaN and `passes` NA;
   `bending` and `radius_of_curvature` equal the `constant_volume()` check's rows (`rtol=1e-12`). A zero limit doesn't
   change that. The ends flag covers only stations within h or h/2 of an end; a separate flag names the undetermined
   checks. On the 45° pipe of 6, `bending` and `radius_of_curvature` are undetermined too.
10. **Jointed pipe (same, pipe length 4 m):** `joint_pullout` is undetermined, `joint_opening`, `joint_outer_opening`
    and the largest closure NaN; `joint_rotation` equals the `constant_volume()` check's.
11. **Building (Jones (2022)'s worked-example geometry, as in `test_check_building.py`, with `None`):** Stage 1's
    settlement and slope, each zone's ends, Δ, Δ/L, bending and diagonal strains equal the `constant_volume()` check's
    (`rtol=1e-12`); horizontal and total strains and `tensile_strain` NaN; `governed_by`, `category`, `label` and
    `severity` NA; every zone check and `damage_category` has `utilization` NaN and `passes` NA, and no category is
    reported.
12. **Views:** `Result.governing()`'s along rows are NaN, not zero; `gs.sweep` over volume loss with a `None` source
    gives NaN utilization and NA passes for the undetermined checks in every row; `repr()` and `to_dict()` carry the
    flags.
13. **No warnings:** none of 4–12 raises a `RuntimeWarning` (the test suite errors on warnings).
14. **Figures:** with `None`, `gs.plot.profile` of 9, 10 and 11 and `gs.plot.cross_section` of 5 and 7 draw no line in
    the panels decision 6 names and carry the note (found by `gid`); every other panel draws as with the method.
    Checked by eye at close-out.
15. **The perpendicular bound:** a property test over θ in [5°, 90°], k or width method, depth and pipe size shows the
    square crossing's peak resultant curvature and combined strains are never exceeded for `toward_axis()` and for
    Loganathan & Poulos with ν in {0.25, 0.5}, at depths above the crown; or, if it fails, the guide and TODO #10 say
    where.
16. **Docs:** every example passes `horizontal_movement` explicitly; the docs build is strict-clean; the Below the
    surface and Getting started guides describe the choice and `None`; `tests/test_published_text.py` passes.

## Plan

Twelve build commits, each with lint, format, mypy and the tests green (`uv run ruff check . && uv run ruff format
--check . && uv run mypy && uv run pytest`). Sessions: steps 1–9 on Opus (a new session after step 5 is a good break),
10–11 on Sonnet, 12 on Opus. New test helpers (a source with `horizontal_movement=None`, the golden case G) go in
`tests/doubles.py`. Acceptance criterion 13 (no `RuntimeWarning`) is checked by every step's tests, since warnings are
errors.

### 1. `horizontal-movement: move the checks' shared helpers to one module` (Opus)
A refactor, no change in behavior (TODO #26's bullet, intent constraint).
- `src/garisenda/_checks.py` (new): `FloatArray`, `TIE`, `Along`, `along_line`, `extreme`, `_utilization`,
  `_read_profile`, `_read_interaction`, `_read_limit`, `_read_limits`, `_interval_assumption`,
  `_unlimited_assumption`, `_add_stations`, moved from `utilities/_continuous_pipe.py` without the leading underscore
  (they're shared now; the module itself is private).
- `src/garisenda/utilities/_continuous_pipe.py`, `utilities/_jointed_pipe.py`, `buildings/_check.py`: import from
  `garisenda._checks`. The jointed pipe still takes `METHOD`, `ASSUMPTIONS` and the barrel from the continuous pipe,
  renamed `barrel`, since the barrel is the continuous-pipe check.
- Tests: the suite, unchanged.

### 2. `horizontal-movement: make horizontal movement a required method` (Opus)
- `src/garisenda/sources/_horizontal_movement.py` (new): `HorizontalMovement` (name, equations, source, assumptions),
  frozen, made only by `constant_volume()` and `toward_axis()`, named as in decision 5; their equations and sources from
  today's trough method records, and the constant-volume and toward-the-axis assumptions moved from the sources'
  `ASSUMPTIONS`. With Oteo's widths, the constant-volume record's source says it is garisenda's derivation.
- `sources/_transverse_trough.py`, `sources/_transverse.py`: `horizontal_movement` required, keyword-only, in
  `@judgments` (what it depends on, how to write each choice); read with `record_method()`; another method or a
  non-method is a `TypeError` listing what each source accepts, with decision 5's reason for `constant_volume()` on the
  surface trough. The field is unchanged; horizontal movement becomes its own `MethodRecord` after the trough's.
- `sources/_loganathan_poulos.py`: docstring only (Eq. 12 comes with the solution, no argument).
- `sources/__init__.py`, `src/garisenda/_sweep.py` (its docstring examples), `sources/_superposition.py` (docstring
  examples): exports and calls.
- Every call in `tests/` and `docs/site/examples/` (about 80) passes `constant_volume()` or `toward_axis()`, so the
  suite and the docs build stay green; the guides' prose waits for step 11. Over 300 lines, mostly one-line call edits.
- Tests: `tests/sources/test_horizontal_movement.py` (new): AC 1, AC 2 for the two methods, AC 3 (each source with its
  method against a frozen copy of today's field, `rtol=0`, `atol=0`, every width method; inputs, method records and
  assumptions on a result). Existing golden values unchanged (AC 3).

### 3. `horizontal-movement: resolve movements through one helper` (Opus)
No change in behavior: every source still gives horizontal movement.
- `sources/_movement.py`: `Movement.horizontal_given` (N,) and `horizontal_directions` (K, 3), shape-checked in
  `__post_init__`; a function `resolved(movement, e, a, order)` (name to settle in the build) returning d^n(u·e)/ds^n
  for n = 0–3 along a, with decision 1's rule (the depth row's part where |e·d| ≤ 1e-10 for every listed d, else NaN,
  only at points where `horizontal_given` is False). The tolerance is `_critical.py`'s perpendicularity tolerance,
  shared, not copied.
- `sources/_transverse.py`, `_transverse_trough.py`, `_loganathan_poulos.py`: fill both fields (all True; the tunnel's
  normal). `_superposition.py`: AND of `horizontal_given`, stacked directions with duplicates removed.
- Consumers switch to the helper: `profile/_movement_profile.py:profile_rows`, `sources/_critical.py:_derivatives`,
  `_checks.py:along_line` (and `buildings/_check.py`'s `displacement @ v`), `plot/_cross_section.py`'s horizontal
  panel. No consumer projects the arrays itself any more (grep for `@ a`, `einsum` over `movement.` in the build).
- Tests: `tests/sources/test_movement.py` (new): the helper against today's projections for random e and a; the
  shape checks; the fields on each source and on a superposition of non-parallel tunnels. The suite unchanged.

### 4. `horizontal-movement: accept None for no horizontal movement` (Opus)
- `sources/_transverse.py`, `_transverse_trough.py`: `horizontal_movement=None` (and `Sourced(None, ...)`) accepted,
  recorded as `"none"`, kind design judgment (as `acceptable_category=None`); x and y rows of every array NaN,
  `horizontal_given` False, one `"within"` flag over every point with decision 3's text, an assumption that it isn't
  given, no horizontal `MethodRecord`.
- `sources/_superposition.py`: a source's NaN rows propagate (the sum already does; check `_sum` keeps NaN and emits no
  warning); the flag is named for its source.
- Tests: `test_horizontal_movement.py`: AC 2 for `None` and `Sourced(None, ...)`, AC 4 (each width method and the
  surface trough). `tests/sources/test_superposition.py`: AC 7's source-level part (rows, given, directions, the
  vertical sum, the flag's name; both with methods unchanged exactly).

### 5. `horizontal-movement: give profiles and critical distances without it` (Opus)
- `sources/_critical.py`: `find_critical_distances` and `find_zeros` skip a function that is NaN at every sample, and
  set scales from finite values only (`np.nanmax` guarded so an all-NaN column gives no scale and no warning).
- `profile/_movement_profile.py`: NaN columns come from the helper; no extra code expected beyond a docstring on which
  columns can be NaN.
- Tests: `tests/profile/test_movement_profile.py`: AC 5 (golden G, surface trough and `transverse_trough` at 2 m), AC 6
  (45°, parallel at offset 5 m, perpendicular from 2 m to 4 m). `tests/sources/test_critical.py`: AC 8's source part
  (exactly 0, ±i, ±√3 i; the superposition's vertical zeros within 1e-9 m of the same troughs with methods; no NaN, no
  extra roots), and AC 7's last case (non-parallel tunnels, lateral NaN).

### 6. `horizontal-movement: leave pipe checks undetermined without it` (Opus)
- `utilities/_continuous_pipe.py`: `_peaks` searches only finite functions; `_checks`/`governing_value` make a check
  undetermined if any row of its analytical column in range is NaN (decision 4), without the ends flag's stations
  being affected; one flag naming the undetermined checks; docstring.
- `utilities/_jointed_pipe.py`: `_joint_peaks` likewise; `joint_pullout`, the opening, outer opening and largest
  closure NaN where axial movement isn't given; `joint_rotation` where the resultant rotation isn't; the barrel follows
  from the continuous pipe; docstring.
- Tests: `tests/utilities/test_continuous_pipe.py`: AC 9 (square and 45°, a zero limit, the two flags).
  `tests/utilities/test_jointed_pipe.py`: AC 10. Both: AC 8's checks part (added peaks and worst joints without NaN).

### 7. `horizontal-movement: leave the building's damage undetermined without it` (Opus)
- `buildings/_check.py`: `_zone_row` gives NaN horizontal, total and tensile strains and NA `governed_by`, `category`,
  `label`, `severity` when ε_h isn't given, never calling `DamageCategories.category` with NaN; `_zone_checks`,
  `_strain_check` and the damage category give NaN utilization and NA passes; one flag; docstring (the rule SPEC §7
  states for buildings).
- Tests: `tests/buildings/test_check_building.py`: AC 11 on Jones (2022)'s geometry against the `constant_volume()`
  check (`rtol=1e-12`).

### 8. `horizontal-movement: carry undetermined checks through the views` (Opus)
- `src/garisenda/_result.py`, `src/garisenda/_sweep.py`: only if the tests show a NaN read as zero or a NA pass
  dropped; otherwise tests only.
- Tests: `tests/test_result.py` (`governing()`'s along rows NaN, `repr()` and `to_dict()` carry the flags),
  `tests/test_sweep.py` (a sweep over volume loss with a `None` source): AC 12.

### 9. `horizontal-movement: check the perpendicular bound for each method` (Opus)
- `tests/utilities/test_perpendicular_bound.py` (new): AC 15, a Hypothesis test over θ in [5°, 90°], k or width method,
  depth above the crown and pipe size, for `constant_volume()`, `toward_axis()` and Loganathan & Poulos with ν in {0.25,
  0.5}: the oblique pipe's peak resultant curvature and combined strains never exceed the square crossing's.
- If one fails: the test asserts where it holds and marks the failing case, and the Continuous pipes guide and TODO
  #10 record it in step 11 and 12; the checks don't change (decision 7). Stop and tell the user before going on.

### 10. `horizontal-movement: say "not given" in the figures` (Sonnet)
- `src/garisenda/plot/_profile.py`, `plot/_building.py`, `plot/_panel.py` (a shared note helper if it fits, `_note`
  exists in `_building.py`): a panel whose quantity is all NaN because it isn't given draws no line and carries the
  note with `gid` `not_given:<panel>` (decision 6).
- `plot/_cross_section.py`: the horizontal panel draws no combined trough and says so; each tunnel's own trough is
  drawn where that tunnel gives it.
- Tests: `tests/plot/test_profile.py`, `test_building_profile.py`, `test_cross_section.py`: AC 14 by `gid`, and every
  other panel as with the method. `rcParams` unchanged, as the plot tests already check.

### 11. `horizontal-movement: document the horizontal movement methods` (Sonnet)
- `docs/site/guides/below-the-surface.md`: the horizontal movement section becomes the choice (the two methods,
  `None`, and Bracegirdle et al.'s Eq. 3 not offered yet, with why, in published wording: no TODO or SPEC references).
- `docs/site/getting-started.md`: the argument where the surface trough is first used.
- `docs/site/guides/continuous-pipes.md`: "A perpendicular pipe bounds an oblique one" names the methods step 9
  covered; a pipe on a grade has no determined bending with `None` (decision 2).
- `docs/site/guides/buildings.md`, `guides/sweep.md`, `figures/cross-section.md`, `docs/site/reference/sources.md`:
  wherever a trough call or its horizontal movement is described.
- `CHANGELOG.md`, Unreleased, Changed: the required argument, `None`, what checks do without it.
- Tests: AC 16, the docs build (`uv run --group docs python docs/prepare_site.py && uv run --group docs zensical build
  --clean --strict`, no `griffe:` warning), `tests/test_published_text.py`.

### 12. `horizontal-movement: close out` (Opus)
- Look at the figures in `docs/site/img/generated/` against SPEC §9 and decision 6 (AC 14's eye check), and fix any
  in this commit.
- Every acceptance criterion reported met or not, with evidence; Python 3.13 and 3.14, and the oldest dependency
  versions (CLAUDE.md's commands).
- `docs/TODO.md`: #31 deleted (it is in SPEC now); #26's "Before TODO #31's build" bullet deleted; #4's Eq. 3 bullet
  says it would be a `horizontal_movement` method for `transverse_trough`; #10's "Shown for one trough" names the
  methods covered.
- `SPEC.md`: only what the build changed or settled. `STATUS.md`: the unit under Done, Next is M5. `CLAUDE.md`: a
  convention if one emerged.

### Notes from the build
- Step 1: `_utilization` became `check_utilization`, not `utilization`: its callers name their result `utilization`.
  The building keeps its own `_unlimited_assumption` (a different signature from the pipes').
- Step 2: the new names' API entries went into `docs/site/reference/sources.md` in step 2, not 11, since
  `tests/docs/test_site.py` requires an entry for every public name. AC 3's "frozen copy of today's field" is
  `tests/sources/data/fields_before_horizontal_movement.npz`, saved from commit 7dd6e88 at 60 points around an oblique
  tunnel (surface, above the crown, below it). Oteo's horizontal-movement assumption and "the source gives none" moved
  from the width's source and assumptions to a new `TroughWidth.constant_volume_assumptions`, added (with "applied by
  garisenda" on the horizontal `MethodRecord`) only when the trough uses `constant_volume()`.
- Step 3: the helper is `garisenda.sources._movement.resolved(movement, e, along, *, order)`, returning (N, order + 1,
  K). There was no named perpendicularity tolerance in `_critical.py`: the 1e-10 was inline in
  `TransverseSurfaceTrough.critical_distances`; it is now `PERPENDICULAR_TOLERANCE` in `_movement.py`, used by both.
  `Along.derivatives` returns the (N, 3) components along, vertical and lateral, not the raw displacement.
- Step 4: AC 7's twin troughs are parallel, so their normals are one direction and `horizontal_directions` has one row
  (duplicates removed), not two; the test checks that. A source with `None` computes its field as with the method and
  then sets the x and y rows to NaN (`without_horizontal`): feeding NaN u_n into `section_tensors` would make the depth
  rows NaN too (NaN × 0).
- Step 6: the ends flag now comes from each station's reach to an end, not from NaN discrete values, which with `None`
  would be every station. The analytical radius of curvature was ∞ where the curvature was NaN; it is NaN now. An
  undetermined check has every value field NaN and `governed_by` NA, not the extreme of the other stations. The joint
  checks need the profile's `along` (pullout) and `vertical` and `lateral` (rotation) at every station; the barrel's
  flag names them too (`barrel(..., extra_needs=...)`). Case G's utility builder is `golden_line` in `tests/doubles.py`.
- Step 7: AC 11 compares against `toward_axis()`, not `constant_volume()`: Jones (2022)'s case is a surface trough. The
  zone checks keep their `zone` number with `category` NA; `damage_category` has `zone` NA too.
- Step 8: `_result.py` changed after all: `repr` said "tension none" for an along column that isn't given (now "not
  given"), "none" for an undetermined check with no limit (now "not determined", keyed on `governed_by` NA, so an
  undetermined joint check's `governed_by` is NA too), and a zone without ε_h printed `nan`. `gs.sweep` needed no
  change.
- Step 9: the bound holds for `constant_volume()` (each width method), `toward_axis()` and Loganathan & Poulos (ν 0.25
  and 0.5), with margin: on a grid of angles 5–89°, depths 0–16 m and diameters 0.05–1.5 m, every oblique extreme is
  sin²θ of the square one or less. The resultant curvature peaks on the tunnel's axis, where the lateral curvature is
  zero (u_n is odd in the offset), so the lateral part never governs. The test reads the check's analytical extremes.
- Step 10: a profile line whose column is NaN at every station isn't drawn. The note's wording, settled in the build: a
  movement column "Not given: the source's horizontal movement" (in a superposition, "horizontal movement of
  'south'"), prefixed by the lines' labels when only some of the panel's are missing ("Along not given: ..."); a
  derived one "Not determined: horizontal movement not given". Notes sit at the top left (missing limits are at the
  right), except the building's tensile strain panel, where the note is centered because the acceptable limit's
  label is at the top left. The panel gid is the title in snake case (`not_given:axial_strain`,
  `not_given:combined_strain`, `not_given:strain_along`). The cross-section's horizontal panel drops the stations too,
  and its legend when nothing labeled is left. Without along movement its critical points aren't stations, so the
  tests compare each line with the method's at the stations both figures share (`assert_drawn_as_with_the_method` in
  `tests/doubles.py`). The building's range no longer calls `DamageCategories.category` with NaN.
- Step 11: the guides' "without horizontal movement" text went into a section of the Below the surface guide, with
  decision 2's table, and a short section each in the Continuous pipes, Jointed pipes and Buildings guides linking to
  it; the profile and cross-section figure pages say what the note means. Bracegirdle et al.'s Eq. 3 is described as
  not offered because it hasn't been read from a clean copy, without the 1.54 and 4.6 ratios, which rest on that
  unchecked reading.
- Step 12: the eye check (AC 14) drew the `None` figures in a scratch script, since the docs' examples all pass a
  method. Two defects, fixed here in `plot/_profile.py`: on a level pipe square to the tunnel, the horizontal panel's
  only line left is the lateral one, exactly zero, and matplotlib (with shared x) scaled its axis to 1e-17, so a panel
  whose data is one level gets ±0.055 about it, as an empty one has (`_unscale_flat`); and that lone line had no
  legend, which is now drawn whenever a panel's other lines aren't given. Tested in `tests/plot/test_profile.py`.
  On the dependency floors, AC 3's exact comparison failed from step 2 on: the frozen copy was saved on numpy 2, and
  numpy 1.26 rounds 40 of its 180 values per array differently, by 2 ulp at most (4.5e-16 relative). The comparison
  stays exact on numpy 2 and allows 1e-15 relative on numpy 1. Python 3.13, 3.14 and the floors pass (1343 tests).
