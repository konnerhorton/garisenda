# Below the surface

A buried utility moves with the ground at its own depth, where the trough is narrower and deeper than at the surface. `gs.sources.transverse_trough` gives the transverse trough at any depth above the tunnel's crown. How its width changes with depth is a method you name: there's no default.

```python
--8<-- "below-the-surface.py"
```

```text
--8<-- "below-the-surface.txt"
```

![The cross-section at the gas main's station, 8 m deep](../img/generated/below-the-surface-cross-section.png)

![The profile along the gas main](../img/generated/below-the-surface-profile.png)

## The width at depth

The trough at depth z is Gaussian, as at the surface. Its width is i(z) = c₀ z₀ + c₁ (z₀ − z), by one of three methods:

- **`gs.sources.mair_trough_width()`**, Mair et al. (1993)'s fit for tunnels in clay, i(z) = 0.175 z₀ + 0.325 (z₀ − z), as Mair & Taylor (1997) give it. It takes no arguments: its coefficients are the method, and can't be swept or overridden. At the surface it gives i = 0.5 z₀. The trough's volume is V_L A per unit length of tunnel at every depth, so a narrower trough is deeper.
- **`gs.sources.oteo_trough_width(trough_width_parameter=k, depth_volume_ratio=θ)`**, Oteo et al. (2003)'s method for Madrid, with the surface width i₀ = k z₀ (their i = α H, with α of the order of 0.5–0.6 from Madrid measurements). The width narrows linearly to zero at the invert, z_i = z₀ + D/2: i(z) = i₀ (z_i − z)/z_i.
- **`gs.sources.oteo_sagaseta_trough_width(ground_parameter=η, depth_volume_ratio=θ)`**, the same method with Sagaseta & Oteo (1974)'s surface width, i₀ = η D (0.52 z₀/D − 0.21), η from 0.75 to 1.25 (Oteo et al. 2003; Díez Rubio & Oteo 2014 give 0.75 for Madrid's Quaternary ground and 1.25 for its *peñuelas* and gypsum).

Oteo's methods take θ, the trough's volume below the surface as a fraction of its volume at the surface: V_L A at the surface, θ V_L A below it. The source gives θ as a correction coefficient of 0.8–1.0 without saying how to choose it, so it's your judgment, with no default. Oteo's figure, as printed, applies θ at the surface too, which would scale the surface trough; garisenda reads θ as a ratio to the volume at the surface, which is 1 there, so θ = 1 within 1 mm of the surface and your θ at every depth below. That is a step just below the surface, and the result's assumptions say so. At the surface, `oteo_trough_width`'s settlement is `transverse_surface_trough`'s with the same k. For granular ground, Oteo's are the methods garisenda offers at depth: Mair's is for clay.

The result records the method by name in `trough_width` (`"Mair et al. (1993), clay"`, `"Oteo et al. (2003), i0 = k z0"` or `"Oteo et al. (2003), i0 after Sagaseta & Oteo (1974)"`), and Oteo's k or η and θ by their names.

## Horizontal movement

The settlement trough doesn't give the horizontal movement by itself: that needs an assumption about how the ground moves, and the checks depend on it (a pipe's axial strain and joint pullout, a building's horizontal strain). So it is a method you name, `horizontal_movement`, required for both Gaussian troughs, with no default. The result records it by name and gives its equations, source and assumptions.

- **`gs.sources.constant_volume()`**, for `transverse_trough` and any width method. The ground's volume doesn't change as it moves, as for undrained clay. Below the surface the trough's volume doesn't change with depth either, so the settlement at every depth fixes the horizontal movement: u = −c₁ (o/i) S, where c₁ is how fast the width narrows with depth in i(z) above.
    - With **Mair's width**, c₁ = 0.325, and the movement points at a point 0.175 z₀/0.325 below the axis (Taylor 1995). At the surface, its settlement is the surface trough's with k = 0.5, but its horizontal movement is 0.325/0.5 = 65 % of the surface trough's toward the axis (Mair & Taylor 1997).
    - With **Oteo's widths**, the movement points at the invert, u = −o S/(z_i − z). Oteo et al. give no horizontal movement: this is garisenda's derivation, from constant volume, and the result's method and assumptions say so. At the surface it is z₀/z_i of the surface trough's.
- **`gs.sources.toward_axis()`**, for `transverse_surface_trough`: each point moves toward the tunnel's axis, u = (o/z₀) S in size (O'Reilly & New 1982, not yet verified against the source). It needs nothing but the surface's settlement. `constant_volume()` can't be given to the surface trough, which has no change with depth for it to work from, and `toward_axis()` can't be given to `transverse_trough`.
- **`None`**, for either trough: no horizontal movement, settlement only. Use it when you don't trust any method on offer, such as the derivation for Oteo's widths, and still want the checks that don't need it. The profile's values that depend on horizontal movement are NaN, never zero, and every station is flagged *within* with the reason: it isn't a validity limit. A check that needs them isn't determined: its value is NaN and `passes` NA, never a pass. See [what each check does without it](#without-horizontal-movement).

In sands, movement toward a point on the centerline, by either method, may underestimate horizontal movement near the edge of the trough (Mair & Taylor 1997); the methods' assumptions say so. Bracegirdle et al. (1996) give horizontal movement at depth toward the axis with Mair's width. It isn't offered yet: its equation hasn't been read from a clean copy of the paper. When it is, it will be another method for `transverse_trough`, and no call written today will change.

### Without horizontal movement

Which of the profile's values are NaN depends on how the asset lies, since a direction across the tunnel can show up in any of its components:

| Asset | `along` and its strains | `vertical`, its slope and curvature | `lateral`, its slope and curvature |
|---|---|---|---|
| Level, square to the tunnel | NaN | given | given (zero) |
| Level, oblique | NaN | given | NaN |
| Level, parallel to the tunnel | given (zero) | given | NaN |
| Square to the tunnel, changing depth | NaN | NaN | given (zero) |

On a pipe on a grade, the direction across it in the vertical plane tilts toward the tunnel, so its vertical movement takes part of the horizontal one: such a pipe has no determined bending without horizontal movement. A building's wall is level, so only its along values are affected.

The checks:

- **A continuous pipe:** axial tension and compression, and the combined tensile and compressive strains, aren't determined; bending and the radius of curvature are, where the resultant curvature is given.
- **A jointed pipe:** joint pullout isn't determined, and the joint opening and closure are NaN; joint rotation is determined where the rotation is given.
- **A building:** Stage 1, the zones, Δ, Δ/L and the beam's bending and diagonal strains are given; each zone's horizontal strain, total strains and tensile strain are NaN, and no damage category is reported. Every zone check and `damage_category` is NaN with `passes` NA.

A check is undetermined if any station in its range lacks a value it needs, since the peak could be at that station. Each check adds a flag naming the checks that aren't determined and why, and the figures say "Not given" or "Not determined" in the panels they leave empty.

With several tunnels, the superposition gives horizontal movement only where every tunnel's source does: a sum that left one out would understate it. The flag names the source that lacks it.

## Ranges

Outside its source's range an input is flagged, not refused: every point is *outside*, and the flag names the input, its value and the range. For Oteo's methods that is θ outside 0.8–1.0 and η outside 0.75–1.25. A θ given in percent by mistake, 90 for 0.9, is far outside and flagged. No range is checked for k: its 0.5–0.6 is approximate, from Madrid measurements, not a stated range.

## Below the crown

The method applies only above the tunnel's crown, at depth z₀ − D/2 (Bracegirdle et al. 1996). A point deeper than that, beside the bore or below it, is flagged *outside*, not raised, and given the trough at the crown's depth, with its derivatives with respect to depth zero. The sewer above, beside the bore at 18.5 m, is flagged at every station. Its first vertex, 5 m from the axis, is also *marginal*: one of the trough's critical points lies 0.525 m beyond it, between it and the bore, where the sewer can't be extended. The search for peaks stops at the bore, and the flag says so. Movements there need another method or a numerical analysis. For Oteo's methods, whose source states no limit, the same limit is garisenda's choice, and the flag says so.

A point inside the bore raises, as does a point above the ground surface.

![The cross-section at the sewer, beside the bore below its crown](../img/generated/below-the-surface-crown.png)

## Loganathan & Poulos's method

`gs.sources.loganathan_poulos` is a different kind of source: Loganathan & Poulos (1998)'s closed-form solution for clay, an elastic half-plane with a ground loss that decays away from the tunnel. It isn't a Gaussian trough and has no width method to choose. It gives settlement and horizontal movement at any point outside the bore, above the crown, beside the bore and below it, so it has no crown limit.

Its three inputs are all required, with no defaults:

- **`equivalent_ground_loss`**, ε₀, a ground loss at the tunnel as a fraction of its area. It isn't the volume loss of a Gaussian trough, and the two aren't interchangeable. Loganathan & Poulos estimate it from the gap parameter g as ε₀ = (4gR + g²)/(4R²) (their Eq. 2); garisenda doesn't make that estimate, so you pass ε₀. The result's assumptions give the surface trough's volume as a percentage of the tunnel's area, so you can compare it with a Gaussian method's volume loss.
- **`poisson_ratio`**, ν, from 0 to 0.5. `gs.presets.undrained_poisson_ratio()` is 0.5, for saturated clays under undrained conditions.
- **`limit_angle`**, β, the angle from the horizontal of the wedge from the springline that bounds the ground loss. `gs.presets.clay_limit_angle()` is 45°, for soft to stiff clays.

A preset's source and caveat go into the result's assumptions. See [`gs.sources.loganathan_poulos`](../reference/sources.md#garisenda.sources.loganathan_poulos) for the equations, including garisenda's reading of a misprint in the paper's Eq. 8 and of β other than 45°.

**Range.** The paper states no range of depth, ground loss or H/D. Every point outside the bore is *within*, with one flag giving the range of the paper's five cases (H/D from 1.25 to 7.10, ε₀ from 0.8 % to 13.7 %). The method is less satisfactory for layered and sandy ground than for uniform clay, and the assumptions say so. A point inside the bore raises, as does a point above the ground surface.

**Below the invert** the settlement is negative: the ground heaves, as the paper's Eq. 10 gives. **The horizontal movement** is the paper's Eq. 12 as published, toward the axis. It comes with the elastic solution, so it isn't a choice and the source takes no `horizontal_movement`: pairing the solution's settlement with another horizontal movement would mix two fields it wasn't derived with.

**Don't mix it with the Gaussian troughs.** `gs.superpose` refuses a Loganathan & Poulos source alongside a `transverse_trough` or `transverse_surface_trough`, since their ground-loss inputs mean different things. Use the same kind of source for every tunnel.

The water main in the example is beside the bore at the tunnel's axis depth, 20 m, below the crown, where the Gaussian troughs flag every station. Here it is within:

![The cross-section at the water main, beside the bore, by Loganathan & Poulos's method](../img/generated/below-the-surface-loganathan-poulos.png)

## The figures

The cross-section draws the trough at the utility's depth, and its panels say which ("Settlement at depth 8 m"). For a Gaussian trough the ±i marks are at i at that depth. Loganathan & Poulos's trough isn't Gaussian, so it has no inflection marks; it is drawn to 3i either side of the axis, with i from the paper's Eq. 9 (scaled by garisenda for β other than 45°), the same at every depth. Where the section passes through a bore, the trough's line breaks. The profile figure is unchanged: it draws the result's values.

## Sweeping k and θ

`oteo_trough_width`'s `trough_width_parameter` is swept as for the surface trough, by the same name, so a sweep written for one works with the other; the example sweeps it with θ = 0.9. `depth_volume_ratio` is swept the same way. The method itself can't be swept: switching it between runs raises, as for any input that isn't varied. To compare Mair's method with Oteo's, run each. See [Sweeps](sweep.md) and [`gs.sources.transverse_trough`](../reference/sources.md#garisenda.sources.transverse_trough).
