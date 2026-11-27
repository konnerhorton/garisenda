# Cross-section

The section across the tunnel at the tunnel station a utility crosses: the trough, the utility on it, and the tunnel and utility to scale.

```python
--8<-- "cross-section.py"
```

![The cross-section at the tunnel station the duct bank crosses](../img/generated/cross-section.png)

## Reading it

Three panels share the offset from the tunnel axis ([Conventions](../conventions.md) gives the signs):

1. **Settlement** at the utility's depth, its axis pointing down.
2. **Horizontal movement** at the utility's depth, perpendicular to the tunnel, by the source's `horizontal_movement` method. The ground moves toward the axis, or toward a point below it, so it is positive left of the axis and negative right of it. With `horizontal_movement=None` the panel draws no trough and says it isn't given; over several tunnels, each tunnel's own trough is still drawn where its source gives one, but not their sum.
3. **The section**, to scale: the ground surface, the tunnel's bore and axis, the utility as a band of its diameter at its axis depth, and the axis depth z₀ and cover C.

On the first two, the curve is the trough, drawn past the utility's ends to three [trough widths](../conventions.md#the-trough-width) (3i) either side of the axis, which holds 99.7 % of the trough's volume; the points are the result's stations along the utility, from its values. The dotted lines are the inflection points, at ±i.

**The depth drawn** is the utility's, for a trough that changes with depth (`gs.sources.transverse_trough`), and the panels' labels say so: "Settlement at depth 8 m". The surface trough (`gs.sources.transverse_surface_trough`) gives the surface's movement at any depth, so it is drawn and labeled at the surface. Where the section passes through a bore, the trough's line breaks. See [Below the surface](../guides/below-the-surface.md).

The trough's curve isn't in the result, which holds the utility's stations only, so the figure evaluates the result's source across the section to draw it. That is for drawing only: the utility's own values are never recalculated.

## Flags

The duct bank above is below the ground surface, and the trough is a surface method, so every station is *outside*: the values are the surface's, and the trough at the duct's depth is narrower ([Below the surface](../guides/below-the-surface.md) gives it). Flagged stations are ringed, and each flag's reason is printed under the figure. Nothing flagged is left unmarked.

## A building

A building is drawn as its wall, to scale, from its foundation level up to its height, above the ground when it is taller than its foundation is deep. The trough panels show the movement at foundation level. For a building check, from the example's second part, each zone end is ticked on the wall's base, each zone is named above it, and where the cut-off falls inside the wall a dotted line marks it on every panel:

![The cross-section at a wall's station, with its zones](../img/generated/cross-section-building.png)

See [Buildings](../guides/buildings.md).

## When it applies

The cross-section needs an asset built from station and offset (`gs.utilities.perpendicular_utility` or `gs.buildings.perpendicular_building`), which knows its tunnel and the tunnel station it crosses. An asset given by its vertices has no section to draw at, so `cross_section` raises.

## Options

`display_units=` takes `length` (m) and `displacement` (mm); `axs=` draws into three axes you already have, as `plt.subplots(3, 1, sharex=True)` returns them. See [`gs.plot.cross_section`](../reference/plot.md#garisenda.plot.cross_section).
