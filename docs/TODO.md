# TODO

Items to think through or research. Each item notes who owns it and the SPEC section it affects.

- **Owner key:** **You** = judgment or research the author does. **Claude** = verification or build-time work.
- When an item is resolved, move the decision into SPEC.md and delete it here.
- Every source named here is a 🔬 candidate from the scope discussion, not yet verified against the source itself.

---

## Sources and methods

### 1. Soil–structure interaction literature review · You and Claude · SPEC §1.3, §13 Q1
- **What depends on it:** §13 Q1, whether closed-form relative-stiffness methods are added before the beam on springs; and the later beam-on-springs phase.
- **Candidates to read:** Bracegirdle et al. (1996), CIRIA Project Report 30, the chart practice uses now; closed-form relative stiffness approaches (Vorster et al. 2005; Klar et al. 2005); soil spring formulas for a beam on springs (ALA 2001).
- **Questions:**
  - Which closed-form methods can be verified, over what range of relative stiffness, and for what imposed profile (a single Gaussian perpendicular to the pipe only, or also skewed and longitudinal)?
  - Which inputs are easy to get wrong: soil modulus and its strain level; HDPE and PVC modulus depending on load duration and temperature; joint stiffness? Each needs a validity limit or a warning.
  - For a beam on springs: soil springs in each direction, joint springs, and verification cases with closed-form solutions.

### 2. Transverse trough sources · Claude (You to supply the papers) · SPEC §2.1
- **To verify:** O'Reilly & New (1982) for trough width (the cohesive and granular linear fits); Peck (1969) for the Gaussian form; the relation between maximum settlement, volume loss and trough width; horizontal movement at the surface.
- **Golden values:** hand calculations now; a worked example from one of these once read.
- **In hand:** Taylor (1995), Eqs. 1–4 and 6, pp. 124–125, and Mair & Taylor (1997), Eqs. 9–10, p. 2362, restate the surface trough and horizontal movement toward the axis (see `docs/reference/sources.md`). They are reviews, so the originals (Peck 1969, O'Reilly & New 1982) still need reading unless the authors' own restatement applies (SPEC §2.1).
- **Used unverified:** the Gaussian form, the volume relation and horizontal movement toward the axis, cited with 🔬 and no equation numbers. Verifying them adds the equation numbers and the validity ranges for k, volume loss and cover, and replaces the "no range checked" assumption and warning (SPEC §5.2).

### 3. Subsurface movements · You and Claude · SPEC §13 Q2
- **To read:** Mair, Taylor & Bracegirdle (1993), *Géotechnique* 43(2), 315–320, the original of the clay method; check its equation and whether it states a validity limit other than the crown. If it does, it governs.
- **Open:** a granular-specific method (SPEC §13 Q2); Oteo et al. (2003) serves meanwhile; below the crown, where the Gaussian trough is flagged, Loganathan & Poulos (1998) give movements for clay, and New & Bowers (1994) is the candidate for granular ground.
- **Not usable:** Oteo & Sagaseta (1981)'s maximum settlement δ_max = Ψ (0.85 − ν) γ D²/E: no values of Ψ are given.
- **To read:** Mair & Taylor (1997) on why horizontal movement toward the axis may underestimate it near the trough's edge in sands; the below-the-surface guide states it without the reason.

### 4. Utility check definitions · You (supply) and Claude (verify) · SPEC §2.1, §7
- **Open** (the checks themselves are built and derived by garisenda, SPEC §7):
  - 🔬 **Eq. 5 (p. 661).** For one Gaussian trough and a joint at the center of a perpendicular pipe, the geometry gives θ = (S_max/i) · 2(1 − e^(−x²/2))/x with x = L/i, at most 0.9025 S_max/i (x = 1.5852); Eq. 5 is 0.7979 S_max/i to small angles. So the geometry exceeds Eq. 5 for 1.026 i < L < 2.347 i, and Eq. 5 isn't "the worst conceivable configuration of joints" for every pipe length. Claude's reading, unchecked: Eq. 5 is the apex rotation of a triangular trough with the Gaussian's depth and volume. Read Attewell et al. (1986) to check where Eq. 5 comes from before using it as a bound or a golden value.
  - 🔬 **Eq. 3 and the pullout limits.** Whether Table 2's pull-out limits were calibrated with the maximum horizontal movement (Bracegirdle et al.'s conservative shortcut) can't be checked until Attewell et al. (1986) is read; the Table 2 preset carries that caveat. A clean copy of Bracegirdle et al. (1996) (the proceedings volume, later CIRIA guidance, or the authors) is needed to read Eq. 3 with certainty. Only if it confirms Eq. 3, offer movement toward the axis at depth as another `horizontal_movement` method for `transverse_trough`, beside `constant_volume()` (SPEC §3, §4); the argument is already required, so no call changes. For comparison: Eq. 3 read as (y/(z₀ − z_p)) S_v is i/(0.325 (z₀ − z)) times garisenda's constant-volume field with Mair's width, 1.54 at the surface, 2.08 at z₀/2, and about 4.6 at the crown for z₀ = 20 m, D = 6 m.
  - To look for: Yeates (1985), "The response of buried pipelines to ground movements caused by tunnelling in soil", for a published joint-by-joint method.

### 5. Pipe length presets · You and Claude · SPEC §4, §7
- Find citable nominal laying lengths by pipe type and diameter (manufacturer catalogs, AWWA or similar standards) for an opt-in preset. Old cast iron mains are the hard case: record what the source says about era and range.

### 7. Building damage · You and Claude · SPEC §2.1
- **To verify:** Burland & Wroth (1974), Boscardin & Cording (1989), Burland (1995, 1997) damage categories, Mair, Taylor & Burland (1996) for the stiffness ratio values of masonry and framed buildings, and how hogging and sagging segments are split.
- **Provisional:** the building check works from the secondary sources in hand, not the originals, while the author looks for the primaries or better secondaries (SPEC §2.1). Burland & Wroth (1974) and Boscardin & Cording (1989) aren't free (BRE / Pentech; ASCE paywall), and Burland (1995) isn't either (IS-Tokyo '95, later in Ishihara (ed.) 1997, pp. 1189–1201). The originals stay 🔬 here.
- **In hand (2026-11-10, local copies in `../sources/`, see its README):** Mair, Taylor & Burland (1996), IS-London '96: Table 1 (damage categories), Table 2 (limiting tensile strain per category), Fig. 3 (hogging and sagging zones split at the inflection point), restating Burland & Wroth (1974) and Boscardin & Cording (1989). Burland (1997), 14th ICSMFE theme lecture (likely gaps and the Jubilee Line, not the method; check whether it's the "Burland (1997)" meant above). Jones, *Soft Ground Tunnel Design*, and Mair (2008), Rankine Lecture, both reviews by others.
- **Under SPEC §2.1:** Mair, Taylor & Burland (1996) is Burland's own restatement, so it can be cited for Burland & Wroth's equations, and its tables of limits can be cited "after" the original. Boscardin & Cording's equations restated there, and anything only in Jones or Mair (2008), are restatements by others, which §2.1 doesn't allow for equations. Each such use is marked provisional, 🔬, so it can be replaced when a primary is found.
- **Read:** Jones (2022), ch. 13, has a worked example (Examples 13.1–13.2) and the corrected beam of Netzel (2009). Mair (2008) has nothing on buildings. **Primaries to find:** Burland (2001), "Assessment methods used in design", CIRIA SP200 Vol. 1, ch. 3, pp. 23–43 (Burland's own later restatement, likely the best source to get); Netzel (2009), Delft PhD thesis (the shear correction to Burland & Wroth); Rankin (1988), Geol. Soc. Eng. Geol. Spec. Publ. 5, pp. 79–92 (the Stage 1 limits); Harris & Franzius (2006), 5th Int. Symp. Geotech. Aspects of Underground Construction in Soft Ground (the z_f/z₀ < 0.2 limit).

### 10. The perpendicular assumption and the longitudinal trough · You and Claude · SPEC §1.3, M6
- **What secondary sources say (not citations):** the longitudinal trough is commonly modeled as a cumulative normal curve (attributed to Attewell & Woodman 1982), and the longitudinal and transverse trough width parameters are "typically assumed" equal (attributed to Attewell et al. 1986, in Zhang et al., arXiv 2201.06332). One thesis summary says observed longitudinal troughs are flatter, which would make the equal-width assumption conservative (Bloodworth, Oxford DPhil thesis). None of this is verified against the primary sources.
- **To verify:** Attewell & Woodman (1982) and Attewell et al. (1986) for the longitudinal form and the equal-width assumption; whether Bracegirdle et al. (1996) or its successor guidance states that perpendicular assessment is conservative, or how it treats parallel pipes.
- **Shown for one trough** (the Continuous pipes guide, "A perpendicular pipe bounds an oblique one"): for one transverse trough, at any depth above the crown, the perpendicular pipe bounds every crossing angle for resultant curvature and combined strain, for each horizontal movement method: `toward_axis()` on the surface trough, `constant_volume()` with each width method, and Loganathan & Poulos (ν 0.25 and 0.5) (`tests/utilities/test_perpendicular_bound.py`, 2026-11-27). The resultant curvature peaks over the axis, where the lateral curvature is zero. Not covered: superposed troughs, a pipe that changes depth, the longitudinal trough and face passage. Bracegirdle et al. (1996, p. 663) note that "bending strains in pipes transverse to tunnels tend to be more severe than for pipes running parallel to tunnels".
- **The original note, for M6:** the argument that the perpendicular case bounds the others: curvature and axial strain scale as sin²θ for a skewed pipe; lateral bending (sin²θ·cos θ, peak near 55°) doesn't govern; and, if the equal width holds, the transverse peak curvature (S_max/i² at the centerline) exceeds the longitudinal peak (about 0.24·S_max/i²). Axial strain during face passage (tensile over the axis ahead of the face) is the case most likely to break the argument, and depends on the horizontal movement model.
- **Still open, for M6:** check the argument numerically, a parallel pipe loaded as a polyline against the same pipe built perpendicular from station and offset, and extend the docs section to the longitudinal trough and face passage.

### 12. The slope criterion for pipes · You · SPEC §7
- Bracegirdle et al. (1996)'s step (a): compare S_max/i with empirical limits, 0.012 for relatively rigid pipes over 200 mm and 0.012–0.040 for flexible pipes under 200 mm (Table 1, p. 661, after O'Rourke & Trautman 1982). Left out for now: garisenda computes the strains it screens for. Some users may want it as a check; it's defined only for one Gaussian trough, so adding it needs a definition for superposed and subsurface troughs, or a flag where it doesn't apply.

### 13. Cited limits and parameters for other materials · You · SPEC §4, §7
- Find published, citable limits for PVC, HDPE, welded steel, concrete and clay pipes: allowable tensile and compressive strain, joint rotation and pullout, and radius of curvature, which no source read so far gives for any material. A limit table that doesn't state its source can't be used. Also the parameters the later soil–structure interaction phase needs (pipe and soil moduli, Bracegirdle et al.'s reduction factor inputs, TODO #1).

### 14. Confirming the utility checks on a real crossing · You · SPEC §12.4
- The spreadsheet isn't trusted as a reference (it roughly follows Bracegirdle et al. (1996) but is incomplete and implemented poorly), so it isn't compared.
- **To find:** another way to check `gs.check_continuous_pipe` and `gs.check_jointed_pipe` on a real crossing, such as a published case history with measured or independently computed pipe strains and joint movements, or another engineer's independent calculation. Checked locally on the work machine; no project data in the repo.

## Figures

### 25. More building figures, if users ask · You · SPEC §9
- **If users ask:** Burland (1995)'s interaction chart (Δ/L against ε_h by category, for a given L/H), drawn from Eqs. 7–10 rather than digitized: each zone has its own L/H, so it is a figure per zone. And the deformed wall drawn exaggerated on the cross-section: the profile's deflection panel shows it to scale, and an exaggerated drawing needs a magnification the reader has to keep in mind.
- **Open with #7:** the buildings guide cites no figure of Mair, Taylor & Burland (1996); their Fig. 3 (zones, chord and Δ) is to be read against the page before it is cited.

### 11. Profile figure details, after user feedback · You · SPEC §9
- **As built, to revisit with users:** the profile joins stations with straight lines, so it looks jagged at a coarse `spacing` (the figure draws only the result's values; a finer spacing smooths it); the lateral lines stay, though they are zero for a perpendicular utility.
- **Open:** whether to drop the lateral lines for a built perpendicular utility, and whether users want a note or a smoother line for coarse spacings.
- **As built, to revisit with users:** in a check's figure, the limit lines set each panel's scale, so a check far below its limit looks flat (the example's bending: 23 µε against 500 µε). It shows the utilization at a glance. The alternative is to scale each panel to its data and mark a limit beyond it at the panel's edge.

## Agent-use review (2026-11-09)

From a whole-package review at `dc59a48` for whether an AI agent can use garisenda to produce work an engineer can sign off, with two trial agents working from the published docs only (one run each: a jointed main over twin tunnels, a welded main over a volume loss sweep). Probe scripts are not kept; each item gives enough to reproduce.

### 15. Flag an asset that ends where the trough is still significant · Claude · SPEC §8.3, §7
- **What happens:** a utility from −3 m to +3 m over a trough with i = 9 m returns `within` with no warnings; `axial_tension` is `none` with `passes=True`, though the tension peak (about ±√3 i ≈ ±15.6 m) is beyond the pipe's ends. A truncated pipe passes, and nothing says its extent was too short.
- The provisional 3 m margin and how it's read are in SPEC §8.3 (🟡).
- **Open:** whether it applies to the profile or only to the checks. Needs its own unit.
- **Still open at the 2026-11-27 review:** reproduced, and on the polyline route too: `Utility(vertices=[(-40, 0, 2), (40, 0, 2)] * u.ft, ...)` over `transverse_trough` with Mair's width (i ≈ 9 m) reports its largest tension at distance 0, the pipe's end, with no flag. STATUS lists it as decided, not built.
- **Notes for the intent:**
  - **Utilities only, probably.** A building wall's ends are real ends: trial C's wall ending 5 m from the axis, inside the sagging zone, is right as computed, and the building check has its own `cutoff`. A utility's ends are where the assessor stopped, and the pipe goes on. Decide whether a building is ever flagged, and say so in SPEC §8.3.
  - **Profile or checks:** a flag on the profile reaches the checks without extra code, because a check carries its profile's flags (a check on a profile with `horizontal_movement=None` shows the profile's flag). The checks are what pass wrongly; the profile's governing values are wrong too ("tension none").
  - **What's in place:** every source has `critical_distances(start=, end=)` (`sources/_transverse.py:314`, `_superposition.py:341`, the trough at depth and Loganathan & Poulos), which `movement_profile` calls over the segment (`profile/_movement_profile.py:197`). Every source also has `trough_extent(start=, end=, multiple=)` (`sources/_movement.py:272`), which the building cut-off uses.
  - **Two rules to choose between:** (a) SPEC §8.3's: call `critical_distances` over the segment extended beyond each end, and flag when one falls beyond an end or within the 3 m margin inside it. (b) Flag when `trough_extent(multiple=m)` isn't inside the asset. (a) follows the peaks the checks use, with no new judgment, but a constant margin doesn't scale with i. (b) is simpler but needs an m. Either way the margin is a constant recorded on the result, as `station_merge_tolerance` is.
  - **Which verdict:** `marginal` (the values are right for the length given, the length is the problem) or `within` plus a warning, as the discrete end gaps use. `outside` would mean the method doesn't apply, which isn't the case.
  - **Several tunnels:** superposition's `critical_distances` already covers every trough, so the rule needs no special case. Test it on twin tunnels with the pipe ending between them.
  - **Tests:** the −3 to +3 m case; an oblique segment (CLAUDE.md's convention); a pipe long enough not to be flagged; and the sweep's `warnings` column.
  - **Docs:** the profile's guide section on stations, and the continuous and jointed pipe guides, should say how far a pipe has to run. Getting started's pipe (−25 m to 30 m, i = 10 m) should stay clear of the flag.

### 23. A governing utilization for a check and a sweep · You · SPEC §5.1, §5.3
- `checks` and `gs.sweep` give no overall governing utilization or pass, so trial B took the maximum itself and bisected for the volume loss at which the pipe stops passing. A symmetric peak reports one location only (trial A).
- **Open:** whether to add a governing row or column (with `None` limits and NA passes handled explicitly), and whether to report both locations of a symmetric peak.
- **Deferred (2026-11-10):** to revisit later; no trigger set.

## Checkpoint 1 (2026-11-10)

### 26. Checkpoint 1's items for review · You · SPEC (several)
- **Promoted from 🟡 to decided, because they shipped; confirm or reopen:** §2.2 the citation format in docstrings; §2.3 the unit's spec says which source governs; §2.4 the 0.5 % tolerance, and derivatives checked against finite differences; §2.5 flagged, not raised; §4 `interaction` named and accepting only `"greenfield"`; §5.2 the three verdicts; §6 SI preferred, and pint first; §7 bending on the resultant; §8.1 station and offset, settlement and depth positive downward, tensile strain positive; §8.3 the idealized straight tunnel; §11 property-based tests, and a sweep row equal to a direct call; §12.2 the package layout (`garisenda.site` comes with M5).
- **Still 🟡, for M5 or later:** §3 the 2D trough placed in 3D (the flags are M5's), a bending polyline; §6 nominal-inch diameters and their preset; §8.2 an `elevation` or `depth` column; §8.3 a real alignment, the vertex error, the end-of-asset margin.
- **SPEC holds one feature's detail:** API signatures and argument lists in §3 (the source interface, the profile, the trough at depth, Loganathan & Poulos's source, superposition), §4 (the presets), §7 (both pipe checks), §8.3 (the building) and §9 (each figure's panels), most of SPEC's lines over 600 characters. Their only other home is merged work files. A `cleanup` unit checks each against its docstring or docs page, moves what's missing there, and cuts SPEC to the cross-cutting rule.
- **For M5's intent:** stepped foundations, deferred to polylines, aren't in M5's scope row yet.

## Docs review (2026-11-13)

### 27. Units on every input · You and Claude · SPEC §6
- **Decided direction:** every quantity needs an explicit unit; a plain number is refused, not read as SI. It isn't clear to a user which plain numbers count as unambiguous, so the current rule (SI where unambiguous, refused for percentages and angles) is hard to predict.
- **Open, for a plan:** `garisenda._inputs.record()`'s `plain_number="read as SI"` path, every builder and source, the examples and most tests; whether vertex arrays (`Utility(vertices=...)`, `Building(vertices=...)`) and mappings such as `pipe_lengths` need units too; the error message that shows how to write each. Getting started says plain numbers are read as SI until then.
- **Still open at the 2026-11-27 review:** `IdealizedTunnel(..., diameter=20, axis_depth=60)` from a project in feet, and `Utility(vertices=[(-40, 0, 2), (40, 0, 2)], diameter=0.3)`, run as meters, with `within` and no warning. `given_as` says "plain number, read as m", but neither the summary nor the warnings show it. STATUS lists SPEC §6's summary line as decided, not built; this item's direction would replace it.
- **Notes for the intent:**
  - **Two ways to close it, and SPEC §6 must change with either:** (a) this item's direction, refusing plain numbers, which makes the summary line moot for lengths; or (b) SPEC §6 as written, keeping plain numbers and listing them in the summary. (a) is the stronger guard. It also matches how agents work: they copy examples, and the examples already use quantities everywhere except the polyline vertices and `trough_width_parameter`.
  - **Where it changes:** 31 calls pass `plain_number="read as SI"` (`grep -rn 'plain_number="read as SI"' src/`), plus the radius limit's default in `_checks.py:131`. Most are lengths in the tunnel, segment, utility and building builders, in `spacing`, and in the building limits. Three more need a decision:
    - **Dimensionless judgments:** k (`sources/_transverse.py:180`, `_trough_width.py:270`), θ and η. A plain number is unambiguous for k, and the docs write `trough_width_parameter=0.5`. Refusing it would mean `0.5 * u.dimensionless` everywhere.
    - **The radius limit** (`_checks.py:131`).
    - **`gs.sweep`'s re-recording of varied values** (`_sweep.py:264`). A sweep over `[0.4, 0.5]` for k has to keep working.
  - **Garisenda's own constants** (`surface_tolerance`, `station_merge_tolerance`, `critical_distance_*`) are recorded as "plain number, read as m". They aren't user inputs, so give them a `given_as` of their own ("constant"), or a user scanning for plain numbers finds false hits.
  - **The error:** `_units.to_si`'s refusal already names the argument and shows the fix (`_EXAMPLES`). Extend it with a length example, `axis_depth=20 * gs.units.m`, and for vertex arrays `[(x, y, depth), ...] * gs.units.m`.
  - **Order:** after #36 (below), so the unchecked-range warning is built on the final input path. Expect a mechanical change across the tests: 22 test files build tunnels from plain numbers (`reference_point=(0, 0)`, `diameter=6.0`).
  - **Docs:** getting started's sentence on plain numbers, the Conventions page, and the continuous-pipes example's oblique pipe (plain vertices with `* u.m` on the array, which works already).

### 29. "Station" for a result's points · You · SPEC §8.5
- A result's points along an asset are called stations (`values` rows, `at_stations`, `station_merge_tolerance`, "critical stations" in the figures), and so is distance along a tunnel. "Station" is correct for both, so this may stay; the docs now say "tunnel station" for the tunnel's and define a result's stations on the Conventions page.
- **Open:** whether to rename the points (e.g. "points") before the API is stable.

### 30. Math not rendered by the local server · Claude · SPEC §12.3
- The getting-started page's display equation renders on GitHub Pages but not under `zensical serve`. Find why (the MathJax setup in `docs/site/javascripts/mathjax.js` and instant navigation's `document$` are the first suspects).

## Trough methods (2026-11-14)

### 32. Volume loss presets from Díez Rubio & Oteo (2014) · You · SPEC §4
- Their §8 (pp. 65–66) gives the settlement volume of large-diameter EPB tunnels in Madrid as equations in H_P/D (the Tertiary cover above the crown over the diameter): a mean law and a stepped upper envelope, with H_P/D < 0.5 needing a special study. Equations, not a chart, so they could become named, cited volume loss presets.
- **Trigger:** when presets for volume loss are designed.

### 33. The originals of Oteo's method · You · SPEC §2.1
- 🔬 **Sagaseta & Oteo (1974)**, "Análisis de la subsidencia originada por la excavación de túneles", 1er Simposio Nacional de Túneles, Vol. 1: the original of i/D = η (0.52 H/D − 0.21), cited through Oteo et al. (2003) and Díez Rubio & Oteo (2014). Not looked for yet.
- 🔬 **Oteo, Arnaiz, Trabada & Melis (1999)**, "The Madrid Model. A semiempirical method for subsidence estimating", WTC '99 Oslo, Vol. 1, pp. 163–170. Not found free (2026-11-14). Not cited for any equation; it may say how θ is chosen.

### 34. Exact derivatives by Taylor arithmetic · Claude · SPEC §3, §12.1
- **Why:** every closed-form source returns exact derivatives to the third, so far derived by hand (the Gaussian trough's tables; Loganathan & Poulos's closed forms). A small evaluator over numbers that carry their own derivatives would let a source's equations be written once, as printed, with no hand algebra and no runtime dependency.
- **Open:** whether its infrastructure (about 150 lines, with its own tests) pays for itself, against hand derivation or code generated with sympy at development time.
- **Trigger:** M6's 3D field, or a third closed-form source (Sagaseta 1987, Verruijt & Booker 1996).

### 35. Loganathan & Poulos's gap parameter from the tunnel, and β from φ · You and Claude · SPEC §2.1, §4
- Loganathan & Poulos (1998), Appendix I, estimate the gap g (and so ε₀, their Eq. 2) from the shield and lining geometry, the face intrusion and workmanship, after Lee et al. (1992) and Lo et al. (1984). garisenda takes ε₀ as a judgment meanwhile. Read both originals before offering it.
- **Trigger:** when a user needs ε₀ from the tunnel's details rather than as a judgment.
- **β from φ:** Loganathan (2011), a Parsons Brinckerhoff monograph, gives β = 45° + φ/2 (not in hand). β is already a required judgment, so it can be added as a named preset without changing the API; it would also confirm garisenda's reading of Fig. 4 for β ≠ 45° (the exponent 1.38x²/(H cot β + R)²).
- **Trigger:** when the monograph is in hand.

## Agent-use review (2026-11-27)

From a whole-package review at `4862720` (after horizontal movement), with three trial agents working from the published docs only (one run each: a jointed main over twin tunnels, a welded main over a volume loss sweep, and a masonry terrace wall over one tunnel). Probe scripts are not kept; each item gives enough to reproduce. Still open from the first review: #15 and #27 (notes added to each), and #23. Closed since: #18's label, #19, #20, #21, #22 and #24.

### 36. A warning where no validity range is checked · Claude · SPEC §5.2, TODO #2
- **What happens:** `transverse_surface_trough` with volume loss 50 %, k = 0.01 or k = 5 gives `within` and `warnings=()`. The only trace is one assumption among 9 to 23. Trial B passed k = 0.35 to `oteo_trough_width`, whose docstring gives 0.5–0.6 for Madrid, and nothing flagged it. SPEC §5.2 decided the warning, and STATUS lists it as decided, not built.
- **Notes for the intent:**
  - **The pattern exists:** Loganathan & Poulos already return a `Flag("within", RANGE, RANGE_LIMIT, every point)` (`sources/_loganathan_poulos.py:549`), and the building check warns that "the staged method states no range of validity of its own". The Gaussian troughs are what's missing: `sources/_transverse.py` (k, volume loss and cover; assumption at line 56) and `sources/_transverse_trough.py` (volume loss, line 72; plus k for `oteo_trough_width`, the assumption at `_trough_width.py:241`).
  - **Where:** each source's `evaluate()` adds the flag to every point, as the trough at depth adds `width.range_flags` (`_transverse_trough.py:579`). Superposition keeps each flag's source, so twin tunnels say which trough. Name the unchecked inputs in the reason, and in `limit` say what would set them (the sources, TODO #2).
  - **Decide:** whether the assumption stays once the warning exists (it duplicates it), and whether a width method without a range (Mair's: no k) needs a flag at all.
  - **A plausibility band is the other option** (`marginal` for, say, k outside 0.2–1.0 or volume loss over 5 %). SPEC §5.2 chose the warning alone until TODO #2 sets real ranges. Trial B's case is the argument for a band: a warning says only that nothing was checked.
  - **Ripple:** the sweep's `warnings` column becomes nonzero for every Gaussian run, the figures' footers gain a line, and the docs' printed outputs (`docs/site/examples/*.txt` from `prepare_site.py`) change. Getting started's warning box says "the result says so in its assumptions", which becomes "in its warnings".
  - **Tests:** one per source and width method, and one through `superpose`.

### 37. An asset nearly parallel to the tunnel passes every check · You · SPEC §1.3, §7, TODO #10
- **What happens:** the same pipe, 2 m deep over a 6 m tunnel at 20 m with 1 % volume loss, with a 100 µε tension limit. Square to the tunnel, its tension utilization is 1.87 and it fails. At 10° to the tunnel it is 0.006; at 0°, parallel, every utilization is NaN and `passes` is True on five checks. The result is `within` with no warning. For a parallel asset the longitudinal trough governs, and garisenda doesn't model it.
- The continuous-pipes guide (section "A perpendicular pipe bounds an oblique one") ends its list of what the bound doesn't cover, the longitudinal trough among them, with "In those cases, give the pipe's real alignment": for the longitudinal case, that lowers the answer.
- **Revisit SPEC §1.3's transverse-only scope. Options:** flag `marginal` or `outside` below a crossing angle (which angle is the judgment); or a warning on every result whose asset isn't square to the tunnel. Either way, correct the guide's sentence. Applies to building walls too.

### 38. Result tables can be edited in place · Claude · SPEC §5.1
- **What happens:** `Result` is a frozen dataclass, but `values`, `checks` and `zones` are live DataFrames. After `c = r.checks; c["value"] = c["value"] * 1e6`, `repr(r)` prints "axial_tension: 187.13 … against 0.0005". After `profile.values["vertical"] *= 1000`, `governing()` reports 12.06 m of settlement and `gs.plot.profile` draws it. A check built from that profile is unaffected, because it recomputes from the source. Agents convert units in place for memos.
- **Fix:** keep the frames private and return copies (`to_frame()` already copies), or make their arrays read-only. Test that changing a returned frame changes neither the summary nor `governing()`.

### 39. A sweep run that raises is easy to miss · You · SPEC §5.3
- **What happens:** `gs.sweep` over volume losses of 0.5, 1, 150 and 2 % records the third run's `ValueError` in the `error` column, with NaN values and no Python warning. `df.filter(like="utilization").max()` then reports 0.88 as the worst case of four runs, though only three ran.
- **Options:** warn once after the sweep with the count and the first error; or make raise-versus-record a required argument. SPEC §5.3 records errors in rows by design.

### 40. Examples' judgments are copied as if they were advice · Claude · SPEC §4, §12.3
- Trial C copied the buildings example's `trough_width_cutoff(multiple=2.5)`. The guide says garisenda chooses no multiple, but the example doesn't. Trial A noted that the only twin-tunnel example (`several-tunnels.py`) puts a buried main on the surface trough, so every station is `outside`. That is deliberate, to show flags, but it is the example an agent copies for twin tunnels.
- **Fix:** mark each judgment in the examples as illustrative, as `continuous-pipes.py` does for its limits ("This example's own limits, for illustration"): the cut-off, `spacing`, `interval` and k. Move several-tunnels to the trough at depth, and show the flags elsewhere (the sweep example already does).

### 41. Locations as offsets as well as distances · You · SPEC §5.1, §8.3
- `checks` (`governing_distance`), `zones` (`start`, `end`) and the summary give distance along the asset only. All three trials converted to offsets by hand for their memos. Trial B read "settlement largest at 50 m" as an offset until it checked the figure, whose top axis has offsets.
- **Option:** for an asset built from station and offset, add the offset beside each distance (`governing_offset`; zone start and end offsets), and say "distance along" in the summary.

### 42. Small friction from the trials · Claude · SPEC §8.5, §9
- `checks` calls a location `governing_distance` and `governing()` calls it `distance`. Trial B hit a `KeyError` on it.
- `elevation_reference="invert"` raises with the three valid values. Add that an invert is inside the pipe: add the wall thickness and use `"bottom"`. Trial A had to assume a wall thickness for a 12-inch cast iron main.
- The building profile figure: the "beyond the cut-off: not assessed" label overlaps the "settlement limit" label, and a zone's "bending" and "diagonal" labels overlap when their strains are close. Seen in trial C's figure (wall −5 m to 35 m, i ≈ 9.7 m, 2.5 i cut-off).
- Twin tunnels with the alignment between the bores still need a dummy tunnel as the reference (#18's remaining part, trial A again).

## Unchecked limits (2026-11-27)

### 43. How far past a utility's ends the end flag searches · Claude · SPEC §8.3 · revisit in M5
- **Provisional, from the unchecked-limits plan review:** the search past each end stops at 100 m, and a sloping utility's descending extension stops at the shallowest tunnel crown, so it never enters a bore. Both are stand-ins until real geometry exists.
- **In M5:** with real alignments and polylines, decide how far the search runs (to 3 trough widths without a fixed cap, or past the polyline's own next segment), and how an extension that descends toward a bore or runs nearly parallel to a tunnel (#37) is handled.
