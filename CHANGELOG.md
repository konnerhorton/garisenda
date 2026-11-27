# Changelog

garisenda is pre-alpha: the API can change between releases, and the transverse trough's sources aren't verified yet, so results are for trying the library, not for design.

## Unreleased

### Added
- **Buildings**, `gs.buildings`: a building's wall, `gs.buildings.Building`, or one built square to a tunnel from station and offsets, `gs.buildings.perpendicular_building`, with its height and foundation depth. `gs.movement_profile` runs along a wall at its foundation level.
- **The building damage check**, `gs.check_building`: Mair, Taylor & Burland (1996)'s staged method. Stage 1 checks the largest settlement and slope along the wall. Stage 2 splits the wall into hogging and sagging zones and gives each its deflection ratio, horizontal strain, bending and diagonal strains, and damage category, with the governing zone. Every choice is an argument you give: the beam (`burland_wroth_beam()`, as practice uses it, or `timoshenko_beam()`), E/G, the damage categories, the cut-off (`no_cutoff()` or `trough_width_cutoff(multiple=...)`), the Stage 1 limits and the acceptable category. A foundation at 0.2 of a tunnel's axis depth or deeper is flagged `outside`.
- **Presets for buildings**, in `gs.presets`: `youngs_to_shear_modulus_ratio(structure=...)` (masonry 2.6, framed 12.5), `damage_categories()` (Table 2) and `preliminary_assessment_limits()` (10 mm and 1/500), each with its source and caveats.
- `Result.zones`, a building check's zones, empty for every other result; `Result.checks` has `zone` and `category` columns; and a sweep over a building check has a `<check>_category` column for its zones and damage category.
- **The building check's figures:** `gs.plot.profile` draws a building check in five panels along the wall: settlement with each zone's chord and deflection, the deflection from the chord with each zone's Δ and Δ/L, the slope, the horizontal strain with each zone's average, and each zone's tensile strains on the damage categories' bands with the acceptable limit. The cut-off is marked on every panel. `gs.plot.cross_section` draws a building as its wall, to scale, with its zones.
- A `slope` display unit, mm/m by default, for `display_units=`.
- `Result.categories`: a building check's damage categories, kept for its figure.
- **A Buildings guide** on the docs site.
- **Oteo et al. (2003)'s trough width at depth**, Madrid's method, for `gs.sources.transverse_trough`: `gs.sources.oteo_trough_width(trough_width_parameter=k, depth_volume_ratio=θ)`, with the surface width i₀ = k z₀, and `gs.sources.oteo_sagaseta_trough_width(ground_parameter=η, depth_volume_ratio=θ)`, with Sagaseta & Oteo (1974)'s i₀ = η D (0.52 z₀/D − 0.21). The width narrows to zero at the tunnel's invert, and the trough's volume is V_L A at the surface and θ V_L A below it. The horizontal movement, which the paper doesn't give, is garisenda's, from constant volume, toward the invert. θ outside 0.8–1.0 and η outside 0.75–1.25 are flagged `outside`. For granular ground, these are the methods offered at depth.
- **Loganathan & Poulos (1998)'s method**, for clay: `gs.sources.loganathan_poulos(tunnel, equivalent_ground_loss=ε₀, poisson_ratio=ν, limit_angle=β)` gives the settlement (Eq. 10) and horizontal movement (Eq. 12, as published) at any point outside the bore, below the crown and the invert too. ε₀ is the equivalent ground loss at the tunnel, not the surface volume loss; the source reports its surface volume loss with `surface_volume_loss`. Its width i_w (Eq. 9, scaled for β) is the same at every depth. Every point is `within`: the paper states no depth range. `gs.plot.cross_section` draws it to 3 i_w either side, with no ±i marks, since its trough isn't Gaussian.
- **Presets for ground movements**, in `gs.presets`: `clay_limit_angle()` (β = 45°, after Cording & Hansmire 1975) and `undrained_poisson_ratio()` (ν = 0.5), each with its source and caveats.
- The Below the surface guide has a section on Loganathan & Poulos's method.
- **A warning where no validity range is checked.** `gs.sources.transverse_surface_trough` and `gs.sources.transverse_trough`, with every width method, flag every point *within* with a reason naming each input whose range isn't checked, with the value used: k, volume loss and z₀/D for the surface trough; volume loss and z₀/D at depth, plus k for `oteo_trough_width`, which Oteo et al. (2003) give as of the order of 0.5–0.6 from Madrid measurements, not as a range. The verdict stays *within*, and the sweep's `warnings` column counts it. `gs.sources.TroughWidth` has `unchecked`, the phrases naming a width method's own unchecked inputs.
- **A utility that ends short of the trough's peaks is flagged *marginal*.** A utility's ends are where you stopped the assessment, not where the pipe stops, and strains past an end aren't checked. If a point where the trough's quantities peak or change sign lies beyond an end, or less than 3 m inside it, `gs.movement_profile`, `gs.check_continuous_pipe` and `gs.check_jointed_pipe` flag that end *marginal* on the stations within 3 m of it, and the reason says how far to extend the utility. The search runs along the utility's line to 3 trough widths from any tunnel's axis, at most 100 m past an end, and stops at the ground surface and short of a bore. `passes` isn't changed by it. The 3 m margin, the 3 trough widths and the 100 m are recorded as inputs (`end_margin`, `end_search_multiple`, `end_search_reach`); the margin is provisional. A building's wall isn't flagged: its ends are the building's. The profile figure shades a flagged end amber.

### Removed
- **`gs.sources.linear_trough_width`**, i = k (z₀ − z): no source gives that width at depth. For a width from your own k, use `gs.sources.oteo_trough_width`, whose settlement at the surface is `transverse_surface_trough`'s with the same k; below the surface its width and movements differ, and it needs θ.

### Changed
- **Horizontal movement is a method you name.** `gs.sources.transverse_trough` and `gs.sources.transverse_surface_trough` take a required, keyword-only `horizontal_movement`, with no default: `gs.sources.constant_volume()` (Taylor 1995) for the trough at depth, with any width method, and `gs.sources.toward_axis()` (O'Reilly & New 1982) for the surface trough. They give the same movements as before, so add `horizontal_movement=gs.sources.constant_volume()` or `horizontal_movement=gs.sources.toward_axis()` to an existing call and its results are unchanged. The method is recorded by name in the result's inputs, with its own equations, source and assumptions. `gs.sources.loganathan_poulos` takes no such argument: its horizontal movement comes with its solution.
- **`horizontal_movement=None`** gives settlement only. Values that depend on horizontal movement are NaN, never zero, and flagged: `along` and its strains, and on an oblique or graded asset some of the lateral or vertical values too. Checks that need them aren't determined (NaN, `passes` NA, never a pass): a continuous pipe's axial and combined strains, a jointed pipe's pullout, and a building's horizontal, total and tensile strains and damage category. Bending, rotation, Stage 1 and Δ/L are still checked where they don't need it. `gs.superpose` gives horizontal movement only where every source does, and `gs.plot.profile` and `gs.plot.cross_section` say "Not given" or "Not determined" in the panels they leave empty.
- A check's analytical radius of curvature is NaN, not infinite, where its curvature isn't given.
- **A utility's `elevation_reference` is `"bottom"`, `"axis"` or `"top"`**, no longer `"invert"`, `"axis"` or `"crown"`. Bottom and top are on the pipe's outside, as its diameter is, so the conversion to the axis is exact and no longer records a wall-thickness assumption. A surveyed invert is inside the pipe: subtract the wall thickness to give the bottom.
- `gs.movement_profile`'s first argument is named `asset`, since it takes a utility or a building. Passing it by position, as every example does, is unchanged.
- The utility's inputs are named for it in a result: `utility.diameter`, `utility.depth`, `utility.station`. A single tunnel's keep their names (`diameter`, `volume_loss`), so no two inputs share a name. A sweep over a utility input names it so: `vary={"utility.depth": ...}`, with your function taking `utility_depth`.
- A source in `gs.superpose` can't be named `utility`.
- Assumptions, messages and docstrings no longer refer to garisenda's internal planning documents. Where a result's method was derived by garisenda, its source says so and points to the docstring that states it.
- The cross-section's messages and notes no longer mention a plan figure, which doesn't exist yet.
- The profile of a building is labeled "Distance along wall", and the cross-section's trough panels for a building say they are at foundation level.
- `gs.sources.TroughWidth` is resolved against the tunnel: `coefficients(axis_depth=..., diameter=...)` gives (c₀, c₁), and `at()` takes the `diameter` too. It has `depth_volume_ratio` (θ, 1 for Mair's method); `surface_coefficient` and `rate` are gone.
- The flag below a tunnel's crown names the width method garisenda applies the crown limit to, where the method's source states none.
- The assumption "no validity range is checked" is gone from the Gaussian troughs' results, and so is the assumption on k for `oteo_trough_width`: the warning above says both.
- `gs.superpose` refuses a Loganathan & Poulos source together with any other kind of source, naming both: its ε₀ and a Gaussian trough's volume loss mean different things. Two or more Loganathan & Poulos sources superpose.

### Fixed
- A continuous-pipe check no longer warns of an overflow where the curvature is subnormal, almost zero; the radius there is infinite.

## 0.1.0 (2026-11-05)

The first usable release: greenfield movements from tunneling along a utility, with their figures and sweeps. It covers milestones M1 and M2 (`SPEC.md` §12.4).

### Sources of movement
- **An idealized straight tunnel**, `gs.sources.IdealizedTunnel`, described by station and offset. `IdealizedTunnel.parallel()` builds a second tunnel at a given offset, such as a twin bore.
- **The transverse trough at the ground surface**, `gs.sources.transverse_surface_trough`: a Gaussian settlement trough and horizontal movement toward the tunnel, from a volume loss and a k you give, with exact strains and curvatures (derivatives, not finite differences).
- **The transverse trough below the surface**, `gs.sources.transverse_trough`, at an asset's own depth. The width at depth comes from a method you name: `mair_trough_width` (Mair & Taylor's method for clay) or `linear_trough_width`, i = k (z₀ − z) from your k. Points below the tunnel crown are flagged.
- **Several tunnels by superposition**, `gs.superpose`. Each tunnel keeps its own volume loss and k, the movements add, and the result records each input with its tunnel and superposition as an assumption.

### The movement along a utility
- **A utility built from station and offset**, `gs.utilities.perpendicular_utility`, perpendicular to the tunnel, with a required elevation reference (`"invert"`, `"axis"` or `"crown"`).
- **The movement profile**, `gs.movement_profile`: movements along and across the utility and their exact derivatives, keyed by distance along it. Stations are added at the field's critical distances (where its components peak, found by root-finding), so no peak between stations is missed, including the peaks between two tunnels.
- **One result shape**, `gs.Result`: the table, every input with its kind and source, the methods, assumptions, warnings and a validity verdict, viewable as a dict, a DataFrame or a text summary. Outside a method's range, points are flagged, not raised.
- **Inputs with units and sources.** Inputs take pint quantities (`gs.units`) and can carry their source with `gs.Sourced`. Judgments such as volume loss and k have no defaults.

### Figures and sensitivity
- **The cross-section**, `gs.plot.cross_section`: the trough, the tunnels and the utility to scale, at the utility's depth.
- **The profile**, `gs.plot.profile`: movement, strain and curvature along the utility, with flagged stations marked.
- **Sweeps**, `gs.sweep`: the same calculation over arrays of one to three inputs, as a table of governing values and verdicts.

### Docs
- The docs site at [konnerhorton.github.io/garisenda](https://konnerhorton.github.io/garisenda/): a getting-started walkthrough, conventions, the figures, guides to sweeps, several tunnels and movements below the surface, and the API reference with its sources.

### Not yet
- Utility checks (strain, curvature, joint pullout and rotation), M3, and building damage, M4.
- Real alignments and polylines, M5, and the longitudinal trough, M6.

## 0.0.1 (2026-11-02)

A placeholder that reserves the name on PyPI. No analysis code.
