# What a result can't vouch for

## Intent

### Goal
A result says when it can't vouch for itself, in its flags rather than only in its assumptions. That covers two cases:
a Gaussian trough whose k, volume loss or cover is in no checked range, and a utility that ends where the trough's peaks
are still to come. Both are decided in SPEC (§5.2, §8.3) and listed in STATUS as decided, not built (TODO #36, #15).

### Why
- **Unchecked ranges pass silently (TODO #36).** `transverse_surface_trough` with 50 % volume loss, k = 0.01 or k = 5
  returns `within` with `warnings=()`. The only trace is one assumption among 9 to 23. At the 2026-11-27 review, trial B
  passed k = 0.35 to `oteo_trough_width`, whose docstring gives 0.5–0.6 for Madrid, and nothing flagged it.
  Loganathan & Poulos already carry a `within` flag saying they state no range (`sources/_loganathan_poulos.py:549`);
  the Gaussian troughs don't.
- **A truncated pipe passes (TODO #15).** A utility from −3 m to +3 m over a trough with i = 9 m returns `within` with
  no warnings, and `axial_tension` is `none` with `passes=True`, though the tension peaks at about ±√3 i ≈ ±15.6 m, past
  both ends. It reproduces on the polyline route too: `Utility(vertices=[(-40, 0, 2), (40, 0, 2)] * u.ft, ...)` over
  Mair's width reports its largest tension at distance 0, the pipe's end. A utility's ends are where the assessor
  stopped, not where the pipe stops.
- **Both change the same outputs:** the sweep's `warnings` and `validity` columns, the figures' footers, the printed
  example outputs (`docs/site/examples/*.txt`) and getting started's warning box. Doing them in one unit regenerates
  those once.
- **Before #27 (units on every input),** whose notes say to build it on this unit's input path, and before M5 adds
  polylines and real alignments.

### Constraints
- **SPEC §2.5, §5.2:** outside or near a limit is flagged, never raised. A limit needs a source, so no plausibility band
  is invented while TODO #2 is open.
- **SPEC §3:** the flags come from the source interface that's already there: `critical_distances(start=, end=)` on
  every source, superposition's covering every trough. A check carries its profile's flags, so a flag on the profile
  reaches every check.
- **SPEC §10, CLAUDE.md:** test with `horizontal_movement=None` too, and on oblique segments as well as perpendicular
  ones.
- **CLAUDE.md:** published text has no internal references, so the flags' reasons and limits say what would set the
  range in words, not as "TODO #2".

### Out of scope
- **Real validity ranges for k, volume loss and cover:** TODO #2, once the sources are verified. This unit's warning is
  what they will replace.
- **Units on every input:** TODO #27, the next unit. It reverses SPEC §6's "a plain float is read as SI" and churns
  about 400 test call sites, so it gets its own intent.
- **An asset parallel or nearly parallel to the tunnel:** TODO #37. Such a segment has no critical distances, so this
  unit's end flag doesn't catch it, and it shouldn't try to.
- **A governing utilization over checks** (TODO #23) and **offsets beside distances** (TODO #41).

### SPEC sections touched
- **§5.2:** `marginal` covers an asset that ends within the margin of a peak or short of one, besides an input near its
  range limit. The paragraph on unchecked ranges names the inputs per source.
- **§8.3:** the end-of-asset bullet loses 🟡: the rule, on the profile, for utilities only, with the 3 m margin still
  provisional. It says why a building's ends aren't flagged.
- Docs: the movement profile guide's section on stations, the continuous and jointed pipe guides (how far a pipe has to
  run), getting started's warning box, and the regenerated example outputs. `CHANGELOG.md`, STATUS's "Decided, not
  built" line, and TODO #15 and #36 deleted, #2 updated.

### Decisions (intent review, 2026-11-27)
All seven proposals agreed by the user.

1. **#36 is a warning, with no plausibility band.** A `within` flag on every point of a Gaussian trough naming the
   unchecked inputs. A band such as "k outside 0.2–1.0 is marginal" would be a range no source gives (SPEC §2.5). Trial
   B's case is the argument for a band; it is answered when TODO #2 sets real ranges.
2. **The matching assumption goes once the flag exists** (`_transverse.py`'s and `_transverse_trough.py`'s "No validity
   range is checked…", and Oteo's k assumption), so the same thing isn't said twice. Any source citation it carries
   moves into the flag's text.
3. **Mair's width is flagged too.** It has no k, but volume loss and cover aren't checked either. Each width method's
   flag names its own unchecked inputs: k for the surface trough and for Oteo's widths, volume loss, cover.
4. **#15's flag is on the profile,** so every check inherits it with no extra code. The checks are what pass wrongly,
   but the profile's governing values are wrong too ("tension none").
5. **#15 uses SPEC §8.3's rule:** ask the source for critical distances over the asset extended past each end, and flag
   when one falls past an end or within the margin inside it. It follows the same peaks the checks use, needs no new
   judgment, and superposition already covers several tunnels. The 3 m margin stays a provisional constant, recorded on
   the result as `station_merge_tolerance` is. Rejected: flagging when `trough_extent(multiple=m)` isn't inside the
   asset, which is simpler but needs a multiple garisenda would have to choose.
6. **The verdict is `marginal`, not `within` with a warning.** The values are right for the length given; the length
   is the problem, so `outside` (the method doesn't apply) is wrong too. The 2026-11-27 trials show agents read the
   verdict and skip the warnings, which is #36's case too.
7. **Utilities only.** A building wall's ends are real ends: trial C's wall ending 5 m from the axis, in the sagging
   zone, is right as computed, and the building check has its own cut-off. SPEC §8.3 says so.

## Spec

### What changes
- **The Gaussian troughs flag their unchecked ranges.** `transverse_surface_trough` and `transverse_trough` (every
  width method) add one `Flag("within", reason, limit, every point)` in `evaluate()`, as Loganathan & Poulos's source
  does. The reason names each unchecked input with the value used, so a reader sees what wasn't checked:
  - surface trough: k, volume loss and z0/D;
  - trough at depth: volume loss and z0/D, plus the width method's own unchecked inputs: k for `oteo_trough_width`,
    with Oteo et al. (2003)'s "alpha of the order of 0.5–0.6 from Madrid measurements (p. 59), not a stated range";
    none for `mair_trough_width` (no inputs) or `oteo_sagaseta_trough_width` (η and θ are checked, flagged `outside`
    beyond their ranges as now).

  The limit says none is checked yet and that the sources' ranges aren't verified. `TroughWidth` gains the field that
  names a width method's unchecked inputs and their text, as `range_flags` does for the checked ones. The three
  assumptions that said the same thing are removed (`_transverse.py`'s, `_transverse_trough.py`'s and
  `OTEO_K_ASSUMPTIONS`); their citation moves into the flag. Superposition keeps each flag with its source's name, as
  now, so twin tunnels give one flag per trough.
- **A utility's profile flags an end that stops short.** In `movement_profile`, for a `Utility` only:
  1. Extend the asset's straight line past each end as far as it is within 3 trough widths of any tunnel's axis in
     plan (the source's `trough_extent(multiple=3)` on a long enough line), stopping at the ground surface for a
     sloping utility. No extension past an end that is already beyond that extent.
  2. Ask the source for `critical_distances` over the whole extended line, once, so the root-finding sources scale
     their tail filter on the trough's own peak, not on its tail.
  3. Flag an end `marginal` when a critical distance lies beyond it, or within the margin, 3 m, inside it. One flag per
     end; its points are the stations within the margin of that end, whose `verdict` in `values` becomes `marginal`.
  4. The reason says which end (first or last vertex), where the critical point is relative to it, and how far to
     extend the utility: X = max over that side's critical distances c, measured past the end (negative inside), of
     c + margin. The limit: every critical distance at least 3 m inside the utility's ends (provisional).

  The margin and the search's 3 trough widths are recorded as inputs of kind "constant or setting", as
  `station_merge_tolerance` is, on a utility's profile only. `check_continuous_pipe` and `check_jointed_pipe`
  recompute their rows, so they find the end flags again at their own rows (plan step 3); `gs.sweep`'s `validity` and
  `warnings` columns pick them up from the check. A building's profile is unchanged.

### Decisions (spec, 2026-11-27)
1. 🟡 **The search stops at 3 trough widths of any axis.** Rule (a) needs a line to search, and a root-finding source
   (superposition, the trough at depth, Loganathan & Poulos) finds zeros anywhere on it, including far tails. Three
   trough widths contain every critical offset of a Gaussian trough (the farthest is √(3 + √6) i ≈ 2.33 i, an oblique
   segment's lateral curvature peak), so for the Gaussian sources it changes nothing: it isn't a judgment there. For
   Loganathan & Poulos it leaves out zeros beyond 3 i, where their Gaussian factor is below e^(−4.5) ≈ 1.1 %. The
   intent rejected rule (b) for needing a multiple; this multiple only bounds the search and is recorded.
2. **One call over the whole extended line,** not one per extension: on an extension alone, `find_critical_distances`
   would scale its 1e-10 tail filter on the tail and report noise as peaks.
3. 🟡 **A sloping utility's extension follows its line and stops at the surface.** Its direction past the end is
   unknown either way; the straight line is what `critical_distances` takes. Every builder in phase 1 makes level
   assets, so only a two-vertex `Utility` can slope.
4. **The flag's points are the stations within the margin of the end,** so the profile figure shades the end that
   stopped short, and `values["verdict"]` agrees with `validity`.
5. **The reason says how far to extend.** An agent can act on a length; "ends where the trough is significant" alone
   is the kind of warning the trials ignored.
6. **The unchecked-range reason gives the values used** (k = 0.35, volume loss 50 %, z0/D = 3.33), for the same reason:
   trial B's k = 0.35 is then on the page.

### Acceptance criteria
Unchecked ranges (#36):
1. `transverse_surface_trough` returns a `within` flag on every point naming k, volume loss and z0/D with their
   values; the result's validity stays `within` and `warnings` has it. Its assumptions no longer say no range is
   checked.
2. `transverse_trough` with each width method returns that flag: volume loss and z0/D for Mair's and for Oteo &
   Sagaseta's; those plus k, with Oteo et al.'s 0.5–0.6 and page, for `oteo_trough_width`. η and θ beyond their
   ranges are still `outside`, beside the new flag.
3. Through `superpose`, twin tunnels give one such flag per trough, each with its source's name.
4. With `horizontal_movement=None` the flag is still there, beside the not-given flag.
5. Loganathan & Poulos's flag is unchanged.

The end of a utility (#15), surface trough with k = 0.5 and z0 = 18 m (i = 9 m) unless stated, spacing 1 m:
6. **Too short:** a perpendicular utility from offset −3 m to +3 m is `marginal` with two flags. The outermost critical
   point beyond each end is √3 i = 15.588 m from the axis, 12.588 m past the end; the reason says to extend by at least
   15.588 m. Points: the stations within 3 m of each end.
7. **Long enough:** a perpendicular utility from −25 m to 30 m over i = 10 m (getting started's) has no end flag: the
   nearest critical points are 7.679 m and 12.679 m inside its ends.
8. **Within the margin:** −20 m to 20 m over i = 10 m: √3 i = 17.321 m is 2.679 m inside each end, so both ends are
   flagged, extend by at least 0.321 m.
9. **Oblique:** over i = 10 m, a utility at 45° to the tunnel from offset −25 m to +25 m (70.711 m long) is flagged at
   both ends by the lateral curvature peak at √(3 + √6) i = 23.344 m offset, 2.342 m inside each end along the
   utility; extend by at least 0.658 m. The same offsets square to the tunnel aren't flagged (7.679 m inside).
10. **Twin tunnels:** axes at offsets −50 m and +50 m, i = 9 m each, a utility from −80 m to 0 m is flagged at its last
    vertex only, with the second trough's outermost critical point at offset 65.588 m: extend by at least 68.588 m.
11. **The trough at depth and Loganathan & Poulos:** a short buried utility over each is flagged at both ends, and a
    long one isn't (the expected critical distances from each source's own `critical_distances` on a long line,
    since they have no closed-form set).
12. **A building's profile** over case 6's geometry has no end flag.
13. **The checks carry it:** `check_continuous_pipe` and `check_jointed_pipe` on case 6's utility are `marginal` with
    the end flags, `passes` unchanged; a `gs.sweep` row has `validity` `marginal` and counts the flags.
14. **The constants are recorded:** a utility's profile has the margin (3 m) and the search multiple (3) among its
    inputs, as "constant or setting".
15. **A sloping utility:** a two-vertex `Utility` rising toward the surface is searched only below the surface, and its
    flags follow cases 6 and 7.
16. `horizontal_movement=None` changes no end flag (the vertical criticals are still found).

Docs and outputs:
17. The movement profile guide's section on stations and the continuous and jointed pipe guides say how far a utility
    has to run and what the flag says. Getting started's warning box says the result says so "in its warnings". The
    example outputs are regenerated; every example's utility is clear of the end flag unless the page says it's shown
    on purpose.
18. The profile, check and sweep figures are looked at once built: the footers' new lines are legible, and a flagged
    end is shaded.

Hand values are compared at 0.5 % plus half a unit in the last printed digit (CLAUDE.md); distances with
`np.isclose(..., rtol=0, atol=1e-6)` for critical distances found in closed form, and 1e-6 m for the root-found ones,
the finder's tolerance being 1e-9 m.

## Plan

Five build commits, each with lint, format, mypy and the tests green (`uv run ruff check . && uv run ruff format
--check . && uv run mypy && uv run pytest`). Sessions: steps 1–3 on Opus, 4 on Sonnet, 5 on Opus. New test helpers (the
i = 9 m and i = 10 m surface troughs, a utility from offsets, the twin tunnels) go in `tests/doubles.py`.

Found while planning, which correct the spec:
- **The checks don't inherit the profile's flags.** `barrel` (`utilities/_continuous_pipe.py:407`, which the jointed
  pipe calls too) recomputes its rows with `profile_rows` at its own stations and takes only the source's flags. The
  #36 flag reaches the checks that way, since it is the source's; the end flag doesn't, so step 3 adds it in `barrel`.
  The spec's "with no code of their own" is wrong for the end flag; step 3 corrects it, and SPEC §8.3's "so every check
  carries it" stays true.
- **`trough_extent` raises on a sloping segment** for the trough at depth (`_transverse_trough.py:492`, the width
  varies with depth), so the search extent can't be asked on the utility's own line when it slopes (step 2).
- **There is no movement profile guide.** The section on stations is getting started's paragraph on stations
  (`docs/site/getting-started.md:50`) and the profile figure page's marks (`docs/site/figures/profile.md:24`).
- **The example outputs aren't committed:** `docs/prepare_site.py` writes them to `docs/site/img/generated/`, which is
  ignored. "Regenerated" means rebuilt and read, and an example changed where its utility is flagged by mistake.

### 1. `unchecked-limits: flag the Gaussian troughs' unchecked ranges` (Opus)
- `src/garisenda/sources/_trough_width.py`: `TroughWidth` gains `unchecked: tuple[str, ...]`, one phrase per
  unchecked input of the method with its value (docstring beside `range_flags`). `oteo_trough_width`:
  `("k = 0.35, which Oteo et al. (2003) give as of the order of 0.5-0.6 from Madrid measurements (p. 59), not as a
  range",)` with the value formatted `:.3g`; Mair's and Oteo & Sagaseta's `()`. `OTEO_K_ASSUMPTIONS` deleted; the
  docstring's "No range is checked for k" points to the flag.
- `src/garisenda/sources/_transverse.py`: the `"No validity range is checked…"` assumption deleted; `_movement` adds
  `Flag("within", reason, limit, every point)` after the below-surface flag. Reason, built from the trough: "No
  validity range is checked for k = 0.5, volume loss 1.5 % or z0/D = 3.33: the sources that would set them aren't
  verified yet." Limit: "none checked yet; the sources' ranges aren't verified". Both texts as module constants with
  placeholders, so the tests and the docs can quote them.
- `src/garisenda/sources/_transverse_trough.py`: the same, naming volume loss and z0/D, then the width's `unchecked`;
  its assumption deleted. The flag doesn't change `verdict` (a `within` flag), so the crown and range flags' verdicts
  are as now.
- `_superposition.py`: no change (it already names each source's flags).
- Tests (AC 1–5): `tests/sources/test_transverse.py`, `test_transverse_trough.py` (each width method, with η and θ
  out of range beside it), `test_oteo_trough_width.py` (the k text, page 59; the old assumption test replaced),
  `test_superposition.py` (twin tunnels, one flag each, named), `test_horizontal_movement.py` (`None`: both flags),
  `test_loganathan_poulos.py` (its flag unchanged). Existing assertions of `warnings == ()` or empty flags on these
  sources (about 19, in those files, `tests/profile/test_movement_profile.py`, `tests/utilities/test_continuous_pipe.py`
  and `tests/buildings/test_check_building.py`) change to "only the unchecked-range flag", through one helper in
  `doubles.py` so the text isn't copied.

### 2. `unchecked-limits: flag a utility that ends short of the trough's peaks` (Opus)
- `src/garisenda/profile/_ends.py` (new):
  - `END_MARGIN = 3.0` (m) and `END_SEARCH_MULTIPLE = 3.0`, recorded by `movement_profile` as `end_margin` and
    `end_search_multiple`, kind "constant or setting", on a utility's profile only (AC 14).
  - `END_SEARCH_REACH = 100.0` (m), how far past each end the search may go, recorded as `end_search_reach`, kind
    "constant or setting", beside them (provisional, TODO #43).
  - `search_ends(utility, source) -> EndSearch`: the extension before the first vertex and after the last (m, ≥ 0)
    and the critical distances on the extended line, shifted so 0 is the first vertex.
    1. The extent: `source.trough_extent(multiple=3)` on a probe line, the utility's plan line extended 100 m each
       way, level at depth 0 (🟡: level, so every source answers whatever the utility's slope; at the surface, where
       every phase-1 trough is widest or as wide, so the extent isn't short). Plan distances convert to distances
       along the utility by its horizontal fraction |(a_x, a_y)|. None, or an end beyond the extent: no extension past
       it. The probe's 100 m (decided at the plan review) also bounds the search on a nearly parallel utility (TODO
       #37), which would otherwise run to 3 i / sin of its angle to the tunnel. An end whose extension is cut short by
       it says so in its reason, if it is flagged: the peaks past 100 m weren't searched.
    2. A sloping utility's rising extension stops at depth 0 (AC 15), and its descending one at the shallowest crown
       of the source's tunnels (decided at the plan review), so the search never enters a bore; for a superposition,
       through `sources/_superposition.py`'s `tunnels()`. Both are provisional until M5's geometry (TODO #43).
    3. One `critical_distances` call over the whole extended line (spec decision 2).
  - `end_flags(search, length, distance) -> tuple[Flag, ...]`: one `marginal` flag per end with a critical distance
    beyond it or within 3 m inside it; points are the rows with distance ≤ 3 m (first vertex) or ≥ L − 3 m (last).
    Reason: "The trough's quantities peak or change sign 12.588 m beyond the utility's first vertex, where strains
    aren't checked. Extend it past its first vertex by at least 15.588 m, so that point is 3 m inside it." (Inside the
    end: "2.679 m inside its last vertex, closer than 3 m".)
    Limit: "every peak or sign change of the trough at least 3 m inside the utility's ends (3 m is provisional)".
  - `with_end_flags(values, flags)`: sets `verdict` to the worse of its own and `marginal` at the flags' points.
- `src/garisenda/profile/_movement_profile.py`: for a `Utility`, `search_ends` replaces the plain
  `critical_distances` call; its distances within [0, L] become the stations (filtered, not clipped, since the ones
  outside are the extension's), then `end_flags` and `with_end_flags`; validity is the worst with them. A `Building`
  keeps the plain call. Docstring: the flag, the constants, the search. On a root-finding source the in-asset critical
  distances now come from the longer line: the same zeros, within the finder's 1e-9 m, so the existing golden values
  hold.
- Errors: a `ValueError` from the search is raised as the profile's now, naming the utility; the crown stop means it
  isn't a bore on the extension.
- Tests: `tests/profile/test_utility_ends.py` (new): AC 6–10 against the hand values in the spec
  (`atol=1e-6`), each reason's numbers parsed and compared; AC 11 with `transverse_trough` (Mair's width) and
  `loganathan_poulos`, expected values from the source's `critical_distances` on a line 20 i long; AC 12; AC 14,
  with the reach; AC 15 (a two-vertex utility rising to 0.5 m deep at its last vertex, short and long; one descending
  toward the tunnel stops at its crown); a utility whose needed extension is past 100 m; AC 16 (cases 6 and 7 with
  `horizontal_movement=None`); the verdict column at the flag's points. `tests/profile/test_movement_profile.py`:
  utilities that are now flagged by design are lengthened, or the flag asserted.

### 3. `unchecked-limits: carry the end flag into the pipe checks` (Opus)
- `src/garisenda/utilities/_continuous_pipe.py`: `barrel` calls `search_ends` and `end_flags` at its own rows and
  `with_end_flags` before the strains, adds the flags beside the source's, and takes them into the verdict. A second
  search per check (🟡: recomputed rather than read back from the profile's warnings, since a flag can't say which end
  it is when both cover every row of a short utility). The jointed pipe inherits it through `barrel`; check that its
  joint rows' verdicts follow.
- Both checks' docstrings: the end flag beside the existing ends flag (which is about discrete values, not the
  trough), and that `passes` isn't changed by it.
- `docs/work/unchecked-limits.md`: the spec's "with no code of their own" corrected.
- Tests (AC 13): `tests/utilities/test_continuous_pipe.py`, `test_jointed_pipe.py` (case 6: `marginal`, the two end
  flags with points at the check's rows, `passes` as without them); `tests/test_sweep.py` (a row's `validity`
  `marginal` and `warnings` counting the flags). Existing check tests on short utilities lengthened or asserted.

### 4. `unchecked-limits: document the warnings and how far a utility runs` (Sonnet)
- `docs/site/getting-started.md`: the warning box says the result says so in its warnings; the "No validity range is
  checked" bullet (line 78) says it's flagged; the stations paragraph (line 50) says how far the utility has to run.
- `docs/site/guides/continuous-pipes.md`, `jointed-pipes.md`: under "The ends", how far a pipe has to run (past the
  last peak by 3 m), what the flag says, and that the pipe's ends are where the assessment stops, not the pipe.
- `docs/site/figures/profile.md`: a flagged end is shaded amber.
- `docs/site/examples/*.py`: build the site, read every output (`docs/site/img/generated/*.txt`); lengthen any
  example's utility that is end-flagged unless the page shows it on purpose (AC 17).
- Tests: `tests/docs/test_site.py` and `tests/test_published_text.py` as they are.

### 5. `unchecked-limits: close out` (Opus)
- Look at the profile, check and sweep figures (AC 18): the footers' new lines legible, a flagged end shaded. A short
  utility's figure is built for the look, not shipped.
- `CHANGELOG.md`: the warning on unchecked ranges and the end flag, in the user's words.
- `STATUS.md`: the "Decided, not built" line loses both items; the unit under Done.
- `docs/TODO.md`: #15 and #36 deleted; #2 says its ranges replace the unchecked-range flag; #43 kept for M5.
- `SPEC.md`: §8.3 checked against what was built (the probe line at the surface, the second search in the checks);
  §5.2 as is.
- Newer Pythons and the dependency floors, before the merge.

### Notes from the build
- **Step 1:** the flag's text and helper are `UNCHECKED_RANGE` and `unchecked_range_flag` in `sources/_movement.py`,
  shared by both troughs. The figures' footers now carry a `Within (...)` line for it on every Gaussian trough.
- **Step 2, the stations stay the utility's own.** The plan had the stations come from the extended search; shifting
  the extended line's distances back by the extension rounds an exact critical point (case J-C's zero lateral rotation
  became 7e-15). So `movement_profile` keeps its own `critical_distances` call for the stations and makes the extended
  one for the flag only: two calls per utility profile, and every existing golden value holds exactly.
- **Only critical distances within the 3 trough widths flag an end,** so a root-finding source's zeros in its far
  tails (Loganathan & Poulos's) don't flag a long utility. Spec decision 1 read as bounding what counts, not only the
  search.
- **An extension also stops short of any bore,** not only at the shallowest crown: a level utility below one tunnel's
  crown, beside it, would otherwise run into the bore.
- **A flagged end's reason says where its search stopped** when it was cut short of the 3 trough widths: by the 100 m
  reach, the ground surface, the crown or a bore.
- 🟡 **An end whose search was cut short with nothing found isn't flagged.** A steep utility rising to the surface 2 m
  past its last vertex, over i = 9 m, isn't flagged there, though the trough's peaks past the surface weren't searched.
  The spec's rule (flag a critical point found) is what was built; flagging an unsearched end too is for the close-out
  to decide. **Decided at the close-out (2026-11-27): kept as built.** A surface or a bore is where the straight line
  can't go, and where the pipe really goes is M5's geometry; recorded in SPEC §8.3 and TODO #43.
- **Close-out:** the profile and continuous-check figures of a utility from −8 m to 8 m over i = 9 m were looked at
  (AC 18): both ends shaded amber, the footer's three flag lines legible. There's no sweep figure; the sweep's flags
  are its `validity` and `warnings` columns.
- **M1's case A (−20 m to 20 m over i = 10 m) is AC 8's geometry,** so its tests now assert the end flags rather than
  lengthen it, which keeps its hand tables. Loganathan & Poulos's 45° pipe (±30 m to ±35 m) and its H/D = 10 utility
  (±40 m to ±90 m) were lengthened; the sweep's hand-table rows expect `marginal` for k = 0.5.
- **A pre-existing overflow** (`1 / curvature` on a subnormal curvature, in `_continuous_pipe.py`), found by
  hypothesis during the build, is fixed in its own commit.
- **Step 4, the example outputs:** two utilities were end-flagged. The sweep's sewer (−20 m to 20 m over i = 10 m, AC
  8's geometry) was flagged by mistake and is lengthened to ±25 m. The below-the-surface sewer beside the bore (5 m to
  25 m, depth 18.5 m) is flagged at its first vertex by a critical point 0.525 m beyond it, between it and the bore, so
  it can't be lengthened; the page says so. The getting-started bullet on unchecked ranges moved out of the
  assumptions list, since it is no longer an assumption.
