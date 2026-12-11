# M5a: real alignments

## Intent

### Goal
A tunnel can be given as its real alignment: an ordered table of axis points with stationing, not only as an idealized
straight tunnel. Every source, superposition, the station-and-offset builders and the movement profile work on it. A
station where the 2D trough doesn't hold (near a tunnel end, on a tight curve, or on an asset nearly parallel to a
tunnel) is flagged `outside`, and a plan figure shows the tunnels, the assets and the flagged stations. This is the first
of M5's three units (SPEC §12.4): M5a real alignments, M5b utilities as bent polylines, M5c buildings as polylines and
footprints, and the `Site`.

### Why
- **SPEC §12.4's M5 row** is next in STATUS. Its acceptance criteria include "flags for ends, curves, parallel runs …
  tested" and "a real alignment reproduced locally". The ends, curves and parallel runs only exist on a real alignment,
  except the parallel run.
- **An asset nearly parallel to a tunnel passes every check (TODO #37).** Today, a pipe at 10° to the tunnel has a
  tension utilization of 0.006 against 1.87 when square to it. At 0° every utilization is NaN, `passes` is True and the
  verdict is `within`. That happens on the idealized tunnel already, so the flag belongs with the other geometry flags
  in this unit, not with the polylines.
- **Twin tunnels whose reference alignment lies between the bores** still need a dummy tunnel (TODO #42, #18's remaining
  part). A real alignment given in its own right answers it.
- **M5b and M5c build on this**: a bent utility and a footprint need a source that works on any tunnel geometry first,
  and M5b's end search (TODO #43) needs real tunnel ends to stop at.

### Constraints
- **SPEC §1.2:** geometry arrives ready to use, in one flat coordinate system and one length unit. garisenda doesn't
  build alignments from design elements (arcs, spirals); a curve arrives as the short straight segments it was
  digitized into.
- **SPEC §3:** sources produce a field that assessments consume as a profile. The alignment changes how a source finds
  each point's offset and axis depth. It doesn't change the profile's interface or the checks. A closed-form source
  still returns exact derivatives, and `critical_distances()` still catches every peak. On an alignment that includes
  the kinks where the nearest alignment segment changes.
- **SPEC §2.5, §5.2:** a limit needs a source, or is garisenda's stated reading with its reason. Outside it, the result
  is flagged, not raised.
- **SPEC §8.1–8.3:** station is plan distance from the first point; offset is perpendicular and positive to the right.
  The table gives depth or elevation, never both, and elevations need the ground elevation. At a vertex the builder
  raises, naming the vertex and station.
- **CLAUDE.md:** test on segments at any angle, and with `horizontal_movement=None`. Real crossings are checked only on
  the work machine; no project alignment goes into the repo.

### Out of scope
- **Utilities as bent polylines, the asset's own curvature terms and the sharp-vertex flag:** M5b. `Utility` still
  takes two vertices here.
- **How far the end search runs past a utility (TODO #43):** M5b, where it has real tunnel ends to stop at.
- **Buildings as polylines and footprints, stepped foundations (TODO #26) and the `Site` (SPEC §8.4):** M5c.
- **The longitudinal trough, and assessing what this unit flags (ends, parallel runs):** M6. This unit flags them.
- **Building alignments from design elements, and GIS import:** SPEC §1.2, never.
- **Skewed station-and-offset assets:** a later phase (SPEC §1.3).

### SPEC sections touched
- **§3:** the 🟡 bullet on the 2D trough placed in 3D becomes the rule. It covers the nearest point, the three flags
  and their verdict. The source interface states what a source takes as its tunnel. `trough_extent` and
  `critical_distances` on an alignment.
- **§8.3:** the real alignment loses 🟡, with its table form. The vertex error loses 🟡. The builders take an
  alignment.
- **§9:** the plan figure, which §9 already names but nothing draws.
- **§1.3:** the idealized-tunnel assumption's wording, now that a real alignment exists. The geometry row for
  M5a's part.
- **§12.4:** the M5 row records the three-unit split.
- Docs: a new guide page, "Real alignments", with its example and figure. The getting-started and several-tunnels pages
  mention it. TODO #37 is resolved, #42's twin-tunnel item and #26's M5 note are updated, and STATUS and `CHANGELOG.md`
  are updated.

### Decisions (intent review, 2026-11-28)
1. **M5 splits into three units:** M5a real alignments with the plan figure; M5b utilities as bent polylines; M5c
   buildings as polylines and footprints, with the `Site`. SPEC §12.4's two-way split (utilities, then buildings) would
   put the alignment and the bent utility in one unit. Each is a sitting's work on its own, and the bent utility needs
   the alignment first.
2. **The trough is applied at each point's nearest point on the alignment, in plan.** A point's offset is its signed
   plan distance to the nearest point on the alignment. Its axis depth, and so its trough width, is the one at that
   point. This gives a settlement that is continuous everywhere. On a bend's outside it wraps around the vertex. On the
   inside it has a kink at the bisector, which is a critical distance. This was chosen over "the segment the point
   projects onto", which is discontinuous near every bend and has to pick a side where a point projects onto two
   segments or none.
3. **The geometry flags are `outside`:** near a tunnel end, on a curve, and on an asset nearly parallel to a tunnel. The
   2D trough doesn't hold there, which is what `outside` means: numerical analysis is needed, or M6's 3D field. Each
   flag's reason names the condition and its distance or angle. `marginal` was rejected because it says the method holds
   but is near a limit.
4. 🟡 **A curve is detected by radius against trough width, not by vertex.** The alignment's plan radius is estimated
   from the deflection over nearby vertices. A point is flagged where that radius is below a multiple of i, so a gently
   curved alignment digitized into many short segments isn't flagged at every vertex. The multiple, and how the radius
   is estimated, are for the spec, each with its reason or source.
5. 🟡 **Proposed: the end and parallel flags use the same kind of rule.** A point is near an end when its nearest
   alignment point is within a multiple of i of the end, or the point lies beyond it. An asset segment is nearly
   parallel when its plan angle to the tunnel is below a set angle. The thresholds are for the spec, from a source if
   one gives them. Otherwise they are garisenda's stated choice, constants recorded on the result as the end margin is,
   not judgments the user passes. TODO #37 asked which.
6. 🟡 **Proposed: a separate `gs.sources.Alignment` class beside `IdealizedTunnel`, not one class with an "ends"
   option.** It is built from the points table, with a diameter and an optional start station, and has
   `station_offset()`. The idealized tunnel keeps its recorded assumption, and an alignment records none, because its
   flags say where it ends and curves. Every source, `superpose` and both builders accept either.
7. 🟡 **Proposed: grade changes aren't flagged.** On a sloping alignment the axis depth varies along it, so i varies
   too. A change of grade makes a kink in i, which is a critical distance, not a flag. The trough's 2D assumption is
   about plan geometry, and grade changes on tunnels are gentle. Revisit if the spec's check of a real profile says
   otherwise.
8. 🟡 **Proposed: "a real alignment reproduced locally" is checked by the user on the work machine.** The repo gets a
   synthetic alignment with the same features: a curve digitized at short spacing, a tight bend, a grade change and two
   ends.
