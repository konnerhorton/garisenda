# Getting started

One crossing from start to finish: a tunnel, its settlement trough, a water main crossing it, the movement along the water main, the two figures, and a sweep over the trough's inputs. The geometry is invented.

```python
--8<-- "getting-started.py:tunnel"
```

An `IdealizedTunnel` is the tunnel of a traditional assessment: straight, with no ends, its axis at a depth below a flat ground surface. Give every quantity with its unit from `gs.units`; a plain number is read in SI where that's unambiguous, and refused where it isn't (an angle could be degrees or radians).

## The trough

```python
--8<-- "getting-started.py:trough"
```

The transverse surface trough is Gaussian: with i = k z₀ the [trough width](conventions.md#the-trough-width), A the tunnel's area and V_L the volume loss,

\[
S_{max} = \frac{V_L A}{\sqrt{2\pi}\, i}, \qquad S(o) = S_{max} \exp\left(-\frac{o^2}{2 i^2}\right)
\]

where o is the offset from the tunnel axis. The equations are on [`transverse_surface_trough`](reference/sources.md#garisenda.sources.transverse_surface_trough).

The trough gives settlement only. Its horizontal movement needs an assumption of its own, `horizontal_movement`: here `gs.sources.toward_axis()`, each point moving toward the tunnel's axis, by (o / z₀) S(o). `None` gives no horizontal movement: the checks that need it, such as a pipe's axial strain, are then not determined rather than taken as zero. [Below the surface](guides/below-the-surface.md#horizontal-movement) covers the choice.

The volume loss, k and the horizontal movement method are **design judgments**, so they have no defaults: leave one out and garisenda says what it depends on and how to set it. A volume loss must be a quantity (`1.0 * u.percent`), because 0.5 could mean 0.5 % or 50 %.

!!! warning "The trough's sources aren't verified yet"
    The method is cited to Peck (1969) for the Gaussian form and to O'Reilly & New (1982) for the trough width, the volume relation and horizontal movement, but the citations haven't yet been checked against the sources themselves. Until they are, no validity range is checked for k, volume loss or cover, and the result says so in its warnings: a *within* flag on every station names the three, with the values used. Treat results as trials of the library, not as design values.

## The utility

```python
--8<-- "getting-started.py:utility"
```

`perpendicular_utility` builds a simple case, a utility crossing perpendicularly to the tunnel at a tunnel station, from one offset to another, as a line in 3D. Distance along the utility runs from the start offset to the end offset. The `elevation_reference` says which point of the pipe the depth is at, the outside of its bottom, its axis or the outside of its top, and has no default; a surveyed invert is inside the pipe, so convert it first ([Conventions](conventions.md#depth-and-elevation)). See [Conventions](conventions.md) for station, offset, depth and signs.

## The movement along it

```python
--8<-- "getting-started.py:profile"
```

```text
--8<-- "getting-started.txt"
```

`movement_profile` evaluates the trough at points along the water main, the result's *stations*. They are keyed by distance along the water main, not by tunnel station ([Conventions](conventions.md#plan)), and `movement_profile` chooses them:

- the water main's two ends;
- every `spacing` along it, from its start; the spacing is a judgment too;
- the trough's critical points, where settlement, strain or curvature peak or change sign, so no peak is missed whatever the spacing.

The water main's ends are where you stopped the assessment, not where the pipe stops, so it has to run past the trough's critical points: garisenda doesn't evaluate the trough beyond an end. If a critical point lies beyond an end, or less than 3 m inside it, that end is flagged *marginal*, its stations within 3 m of the end are shaded in the profile, and the reason says how far to extend it. The 3 m is provisional. Here, with i = 10 m, the outermost critical points are √3 i ≈ 17.3 m either side of the axis, so the water main, from −25 m to 30 m, is clear of them. A utility crossing at an angle has to run farther: its lateral curvature peaks at about 2.33 i from the axis. A building's wall isn't flagged, because its ends are the building's.

The text above is the result's summary, its `repr()`; the full table is `result.values` (or `result.to_frame()`), with units in `result.values.attrs["units"]`.

Every result has the same parts:

- `values`: one row per station, keyed by `distance` along the utility, with the movement (`along`, `vertical`, `lateral`), the strain along it, slopes and curvatures, and each station's verdict;
- `governing()`: the extremes, the largest settlement, tension, compression, hogging and sagging, with where they occur;
- `validity` and `warnings`: whether every station is within the method's range, and what's flagged where;
- `inputs`, `method` and `assumptions`: every input as used with its source, the equations and their sources, and what the method assumes and garisenda can't check.

```python
--8<-- "getting-started.py:governing"
```

### What the assumptions mean

Each result lists its assumptions in `result.assumptions`. For this one:

- **Steady state:** the trough is the final one, long after the face has passed. The movements while the face approaches aren't considered.
- **Transverse trough only:** the trough across the tunnel is used; the longitudinal trough ahead of the face isn't.
- **Gaussian trough:** settlement follows the normal curve above.
- **Ground moves toward the tunnel axis,** which sets horizontal movement from settlement.
- **The surface trough is applied at each point's plan position, whatever its depth.** Below the surface the trough is narrower, so a buried utility's settlement and curvature are underestimated. Every station below the surface is flagged *outside*, and the figures mark it. [Below the surface](guides/below-the-surface.md) gives the trough at depth.
- **Idealized straight tunnel:** no ends, shafts, curves or junctions.
- **Perpendicular:** a utility built from station and offset crosses square to the tunnel, whatever its real angle.
- **Greenfield:** the utility follows the ground. Its stiffness and its interaction with the soil are ignored. Whether the pipe can take the movement is a separate check: `gs.check_continuous_pipe` or `gs.check_jointed_pipe` (see [Continuous pipes](guides/continuous-pipes.md) and [Jointed pipes](guides/jointed-pipes.md)).

That no validity range is checked for k, volume loss or cover, because the sources are unverified (above), isn't among the assumptions: it's in the warnings, the *within* flag in the summary above, so the figures' footers print it too.

## The figures

```python
--8<-- "getting-started.py:figures"
```

![The cross-section at the tunnel station the water main crosses](img/generated/getting-started-cross-section.png)

The [cross-section](figures/cross-section.md) shows the trough across the tunnel at the tunnel station the water main crosses, with the result's stations along the water main on it, and the tunnel and water main to scale.

![The profile along the water main](img/generated/getting-started-profile.png)

The [profile](figures/profile.md) shows the movement, strain and curvature along the water main, with the governing values marked.

## A sweep

Volume loss and k are judgments, so the next question is how much the answer depends on them. `gs.sweep` runs a function you write over values of one to three inputs and tabulates the governing values, one row per run:

```python
--8<-- "getting-started.py:sweep"
```

Settlement and strain are in m and dimensionless (the table's units are in `table.attrs["units"]`). The [sweep guide](guides/sweep.md) covers the rest.
