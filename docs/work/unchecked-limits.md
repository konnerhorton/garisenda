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
