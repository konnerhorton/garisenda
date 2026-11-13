# Conventions

```python
--8<-- "conventions.py"
```

```text
--8<-- "conventions.txt"
```

## Plan

Every input in a site uses **one flat coordinate system and one length unit**: x and y in plan, with no datum or projection recorded.

A tunnel's **plan direction** is an azimuth, clockwise from the +y axis, so it is a bearing when +y is north. An azimuth must be a quantity (`30 * u.degree`), because 30 could be degrees or radians.

**Station** is distance along a tunnel in plan, from its reference point, where it is `reference_station` (0 unless given, so a project's existing stationing can be used as it is). **Offset** is horizontal and perpendicular to the tunnel, **positive to the right looking toward increasing station**. Above, the tunnel heads 30° east of north, so the sewer's start, at offset -15 m, is to the north-west of the axis.

**Station has two meanings in these docs.** A *tunnel station* is the distance along a tunnel, as above; a utility built from station and offset crosses the tunnel at one. A result's *stations* are the points along a utility or a wall where it is evaluated, each keyed by its `distance` along the asset, not by a tunnel station. `gs.movement_profile` chooses them: the asset's two ends, every `spacing` between them, and the trough's critical points, where settlement, strain or curvature peak or change sign.

## Depth and elevation

**Depth is positive downward** from the ground surface. The ground surface is flat: give depths, or elevations with the ground elevation, in the site's one length unit.

A utility's diameter is its **outside diameter**, and its level is given at one of three points on its outside, which the builder's `elevation_reference` names; it has no default:

- `"bottom"`: the outside of the pipe's bottom, D/2 below the axis;
- `"axis"`: the pipe's axis;
- `"top"`: the outside of the pipe's top, D/2 above the axis.

garisenda works with the axis. Above, the sewer's bottom is at elevation 96.4 m under ground at 100.0 m, with D = 0.6 m, so its axis is at depth 3.6 - 0.3 = 3.3 m.

A surveyed **invert** is the inside of the bottom, not the outside, so it isn't `"bottom"`: subtract the wall thickness from an invert elevation (or add it to an invert depth) and give the result as `"bottom"`. garisenda doesn't know the wall thickness, so it doesn't do this for you.

## Signs

| Quantity | Positive |
|---|---|
| Settlement (`vertical`) | downward |
| Horizontal movement across a tunnel | to the right, toward increasing offset |
| `along` | toward increasing distance along the utility |
| `lateral` | to the right, looking along the utility |
| Strain (`along_strain`) | tension |
| Curvature (`vertical_curvature`) | hogging; sagging is negative |

The figures use the same signs. The [profile](figures/profile.md) draws `along` and `lateral` against distance along the utility, with each panel's convention written on it; the [cross-section](figures/cross-section.md) draws horizontal movement across the tunnel, positive toward increasing offset.

Settlement positive downward makes a trough's curvature negative (sagging) over the tunnel and positive (hogging) toward its edges.

Distance along a utility runs from its first vertex, which for a built utility is its start offset. Reversing a utility changes the sign of `along`, the slopes and `along_strain_gradient`, but not of settlement, strain or curvature.

## The trough width

A transverse trough is Gaussian, the normal curve, and its **trough width** i is the curve's standard deviation: the offset from the tunnel axis to the trough's **inflection point**, where its curvature changes from sagging to hogging. Settlement there is 0.61 of the maximum, S_max, over the axis. The trough has no edge, but at ±3i settlement is about 1 % of S_max, and 99.7 % of the trough's volume is between ±3i, so figures draw the trough to three trough widths either side of the axis.

![The trough width i on a Gaussian trough: the inflection points at ±i, and ±3i, between which 99.7 % of the trough's volume lies](img/generated/trough-width.png)

At the surface, i = k z₀, with k the trough width parameter, a judgment you give; below the surface, i depends on depth (see [Below the surface](guides/below-the-surface.md)).

## Units

Results are in SI: lengths and movements in m, strains dimensionless, curvatures in 1/m, with each column's unit in `result.values.attrs["units"]`. Figures show movements in mm, strains in microstrain, curvatures in 1/km and angles in degrees, unless `display_units=` says otherwise; every axis label gives its unit.
