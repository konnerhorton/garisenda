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

garisenda assumes the ground's volume doesn't change as it moves, as for undrained clay. Below the surface the trough's volume doesn't change with depth, by any of the methods, so once the settlement is known at every depth that assumption fixes the horizontal movement: it isn't a separate choice. It is u = −c₁ (o/i) S, where c₁ is how fast the width narrows with depth in i(z) above.

- With **Mair's method**, c₁ = 0.325, and the movement points at a point 0.175 z₀/0.325 below the axis (Taylor 1995). At the surface, its settlement is the surface trough's with k = 0.5, but its horizontal movement is 0.325/0.5 = 65 % of the surface trough's, which points at the axis (Mair & Taylor 1997).
- With **Oteo's methods**, the movement points at the invert, u = −o S/(z_i − z). Oteo et al. give no horizontal movement: this is garisenda's derivation, from constant volume, and the result's method and assumptions say so. At the surface it is z₀/z_i of the surface trough's. In sands, vectors toward a point on the centerline may underestimate horizontal movement near the edge of the trough (Mair & Taylor 1997); the assumptions say that too.

## Ranges

Outside its source's range an input is flagged, not refused: every point is *outside*, and the flag names the input, its value and the range. For Oteo's methods that is θ outside 0.8–1.0 and η outside 0.75–1.25. A θ given in percent by mistake, 90 for 0.9, is far outside and flagged. No range is checked for k: its 0.5–0.6 is approximate, from Madrid measurements, not a stated range.

## Below the crown

The method applies only above the tunnel's crown, at depth z₀ − D/2 (Bracegirdle et al. 1996). A point deeper than that, beside the bore or below it, is flagged *outside*, not raised, and given the trough at the crown's depth, with its derivatives with respect to depth zero. The sewer above, beside the bore at 18.5 m, is flagged at every station. Movements there need another method or a numerical analysis. For Oteo's methods, whose source states no limit, the same limit is garisenda's choice, and the flag says so.

A point inside the bore raises, as does a point above the ground surface.

![The cross-section at the sewer, beside the bore below its crown](../img/generated/below-the-surface-crown.png)

## The figures

The cross-section draws the trough at the utility's depth, and its panels say which ("Settlement at depth 8 m"). The ±i marks are at i at that depth. Where the section passes through a bore, the trough's line breaks. The profile figure is unchanged: it draws the result's values.

## Sweeping k and θ

`oteo_trough_width`'s `trough_width_parameter` is swept as for the surface trough, by the same name, so a sweep written for one works with the other; the example sweeps it with θ = 0.9. `depth_volume_ratio` is swept the same way. The method itself can't be swept: switching it between runs raises, as for any input that isn't varied. To compare Mair's method with Oteo's, run each. See [Sweeps](sweep.md) and [`gs.sources.transverse_trough`](../reference/sources.md#garisenda.sources.transverse_trough).
