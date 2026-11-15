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
  - 🔬 **Eq. 3 and the pullout limits.** Whether Table 2's pull-out limits were calibrated with the maximum horizontal movement (Bracegirdle et al.'s conservative shortcut) can't be checked until Attewell et al. (1986) is read; the Table 2 preset carries that caveat. A clean copy of Bracegirdle et al. (1996) (the proceedings volume, later CIRIA guidance, or the authors) is needed to read Eq. 3 with certainty. Only if it confirms Eq. 3, offer movement toward the axis as a named horizontal movement method, required with no default (SPEC §2.3). For comparison: Eq. 3 read as (y/(z₀ − z_p)) S_v is i/(0.325 (z₀ − z)) times garisenda's constant-volume field with Mair's width, 1.54 at the surface, 2.08 at z₀/2, and about 4.6 at the crown for z₀ = 20 m, D = 6 m.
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
- **Shown for one trough** (the Continuous pipes guide, "A perpendicular pipe bounds an oblique one"): for one transverse trough, at any depth above the crown and with either width method, the perpendicular pipe bounds every crossing angle for resultant curvature and combined strain. Not covered: superposed troughs, a pipe that changes depth, the longitudinal trough and face passage. Bracegirdle et al. (1996, p. 663) note that "bending strains in pipes transverse to tunnels tend to be more severe than for pipes running parallel to tunnels".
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

### 23. A governing utilization for a check and a sweep · You · SPEC §5.1, §5.3
- `checks` and `gs.sweep` give no overall governing utilization or pass, so trial B took the maximum itself and bisected for the volume loss at which the pipe stops passing. A symmetric peak reports one location only (trial A).
- **Open:** whether to add a governing row or column (with `None` limits and NA passes handled explicitly), and whether to report both locations of a symmetric peak.
- **Deferred (2026-11-10):** to revisit later; no trigger set.

## Checkpoint 1 (2026-11-10)

### 26. Checkpoint 1's items for review · You · SPEC (several)
- **Promoted from 🟡 to decided, because they shipped; confirm or reopen:** §2.2 the citation format in docstrings; §2.3 the unit's spec says which source governs; §2.4 the 0.5 % tolerance, and derivatives checked against finite differences; §2.5 flagged, not raised; §4 `interaction` named and accepting only `"greenfield"`; §5.2 the three verdicts; §6 SI preferred, and pint first; §7 bending on the resultant; §8.1 station and offset, settlement and depth positive downward, tensile strain positive; §8.3 the idealized straight tunnel; §11 property-based tests, and a sweep row equal to a direct call; §12.2 the package layout (`garisenda.site` comes with M5).
- **Still 🟡, for M5 or later:** §3 the 2D trough placed in 3D (the flags are M5's), a bending polyline; §6 nominal-inch diameters and their preset; §8.2 an `elevation` or `depth` column; §8.3 a real alignment, the vertex error, the end-of-asset margin.
- **SPEC holds one feature's detail:** API signatures and argument lists in §3 (the source interface, the profile, the trough at depth, Loganathan & Poulos's source, superposition), §4 (the presets), §7 (both pipe checks), §8.3 (the building) and §9 (each figure's panels), most of SPEC's lines over 600 characters. Their only other home is merged work files. A `cleanup` unit checks each against its docstring or docs page, moves what's missing there, and cuts SPEC to the cross-cutting rule.
- **Before TODO #31's build:** `buildings/_check.py` imports 5 private helpers from `utilities/_continuous_pipe.py` and `utilities/_jointed_pipe.py` imports 8 (`_read_profile`, `_read_limit`, `_read_interaction`, `_utilization` and others); move them to a shared private module before #31 changes the checks (a continuous pipe's axial strain, a jointed pipe's pull-out, a building's horizontal strain).
- **For M5's intent:** stepped foundations, deferred to polylines, aren't in M5's scope row yet.

## Docs review (2026-11-13)

### 27. Units on every input · You and Claude · SPEC §6
- **Decided direction:** every quantity needs an explicit unit; a plain number is refused, not read as SI. It isn't clear to a user which plain numbers count as unambiguous, so the current rule (SI where unambiguous, refused for percentages and angles) is hard to predict.
- **Open, for a plan:** `garisenda._inputs.record()`'s `plain_number="read as SI"` path, every builder and source, the examples and most tests; whether vertex arrays (`Utility(vertices=...)`, `Building(vertices=...)`) and mappings such as `pipe_lengths` need units too; the error message that shows how to write each. Getting started says plain numbers are read as SI until then.

### 29. "Station" for a result's points · You · SPEC §8.5
- A result's points along an asset are called stations (`values` rows, `at_stations`, `station_merge_tolerance`, "critical stations" in the figures), and so is distance along a tunnel. "Station" is correct for both, so this may stay; the docs now say "tunnel station" for the tunnel's and define a result's stations on the Conventions page.
- **Open:** whether to rename the points (e.g. "points") before the API is stable.

### 30. Math not rendered by the local server · Claude · SPEC §12.3
- The getting-started page's display equation renders on GitHub Pages but not under `zensical serve`. Find why (the MathJax setup in `docs/site/javascripts/mathjax.js` and instant navigation's `document$` are the first suspects).

## Trough methods (2026-11-14)

### 31. Horizontal movement, across all methods · You and Claude · SPEC §3, §7, §10
- **Why:** each method handles horizontal movement differently, and the checks depend on it (a continuous pipe's axial strain, a jointed pipe's pull-out, a building's horizontal strain). Today: the Gaussian trough derives it from constant volume (Taylor 1995), toward a point below the axis for Mair's width; Oteo (2003) gives none, so garisenda derives it from constant volume, which holds below the surface since θ is constant there (toward the invert; the step at the surface breaks it); Loganathan & Poulos (1998) give their own closed form (Eq. 12), used as published, from a field whose volume isn't constant (ν < 0.5, and a ground loss that decays away from the tunnel); Bracegirdle et al. (1996)'s Eq. 3, movement toward the axis, waits on #4; in sands, movement toward the axis may underestimate it near the trough's edge (#3).
- **Open, for a unit of its own:** whether horizontal movement is a named method chosen separately from the vertical one (required, no default, SPEC §2.3), and which methods are offered; what a result and each check do when a source doesn't give it; whether a source with no horizontal movement can be combined with one that has it by superposition; how far the perpendicular-pipe bound (#10) holds for each.
- **Trigger:** after the Oteo and Loganathan & Poulos units, before M5.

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
