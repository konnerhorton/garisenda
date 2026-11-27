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
  `station_merge_tolerance` is, on a utility's profile only. A check carries its profile's flags and validity, so
  `check_continuous_pipe`, `check_jointed_pipe` and `gs.sweep`'s `validity` and `warnings` columns pick it up with no
  code of their own. A building's profile is unchanged.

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
