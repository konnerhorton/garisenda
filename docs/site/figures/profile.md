# Profile

The movement along a utility, against distance along it.

The profile and the [cross-section](cross-section.md) are different views. The cross-section cuts across the tunnel at the tunnel station a utility crosses, and draws the trough beyond the utility's ends with the tunnel and utility to scale. The profile runs along the utility and draws what the result holds: strain, curvature, the governing values and the flags. For a utility square to the tunnel, the only kind the builders make, they follow the same line, so their settlement panels look alike. A utility given by its vertices can cross at any angle, and its profile is then not the trough across the tunnel; it has no cross-section ([When it applies](cross-section.md#when-it-applies)).

```python
--8<-- "profile.py"
```

![The profile along the gas main: settlement, horizontal movement, strain along and curvature](../img/generated/profile.png)

## Reading it

Four panels share distance along the utility, with the offset from the tunnel axis along the top for a utility built from station and offset:

1. **Settlement**, its axis pointing down, so the trough hangs as it does in the ground.
2. **Horizontal movement**: `along` the utility, positive toward increasing distance (to the right on the page), and `lateral`, positive to the right looking along it. For a utility square to the tunnel, all horizontal movement is along it, and lateral is zero.
3. **Strain along** the utility, tension positive.
4. **Curvature**: vertical, hogging positive and sagging negative, and lateral.

Each panel's sign convention is above it on the right. The figure draws the result's values and never recalculates them: lines join the stations, so a finer `spacing` gives a smoother line. The peaks are always stations, so the marked values are exact whatever the spacing.

## Marks

- **Governing values** (`result.governing()`): the largest settlement, tension, compression, hogging and sagging, each a point with its value.
- **Critical stations**: red ticks along the bottom of each panel, where the trough's quantities peak or change sign.
- **Flags**: stations that aren't *within* the method's range are shaded, pink for *outside* and amber for *marginal*, and each flag's reason is printed under the figure with its range of distance. A utility below the ground surface, for one, is shaded over its length, and a utility that ends short of the trough's peaks is shaded amber over the last 3 m at that end. Nothing flagged is left unmarked.
- **Not given**: a panel whose quantity isn't given, such as horizontal movement from a trough made with `horizontal_movement=None`, draws no line for it and says "Not given" with the source; one derived from it, such as axial strain, says "Not determined". The other panels draw as usual.

## A continuous-pipe check

A result of `gs.check_continuous_pipe` is drawn in six panels: settlement and horizontal movement as above, then axial strain, curvature (vertical, lateral and resultant), bending strain at the outermost fiber (vertical, lateral and resultant), and combined tensile and compressive strain.

![A continuous-pipe check in six panels](../img/generated/continuous-pipes.png)

- **Analytical and discrete:** analytical values are solid lines, discrete ones dashed in the same color, with gaps near the ends, where a station has no discrete value.
- **Limits:** thin gray lines, labeled with their value: the tensile limit above zero and the compressive limit below it, the bending limit, and the radius limit as ±1/R on the curvature panel, since a radius is infinite where the pipe is straight. A check given no limit draws no line, and its panel says so.
- **Checks:** each check's governing value is marked with its value and utilization (`u`), the radius at its curvature. The largest settlement is marked as for a profile.

The example is on the [Continuous pipes](../guides/continuous-pipes.md) page.

## A jointed-pipe check

A result of `gs.check_jointed_pipe` is drawn in eight panels: the continuous check's six, with the discrete values at the pipe length, then two for the joints.

![A jointed-pipe check in eight panels](../img/generated/jointed-pipes.png)

- **Joint rotation:** vertical, lateral and the resultant, in degrees, with the rotation limit.
- **Joint opening:** at the pipe's axis, solid, and the outer opening, dashed, with the pullout limit above zero. The largest closure, below zero, is marked and labeled as not checked.
- **Gaps:** there's no rotation within one pipe length of an end and no opening within half of one, so the lines stop short of the ends.
- **Checks:** the worst joint for each check is marked with its value and utilization, as for the barrel.

The example is on the [Jointed pipes](../guides/jointed-pipes.md) page.

## A building check

A result of `gs.check_building` is drawn in five panels against distance along the wall, at its foundation level, from the example's second part:

![A building check in five panels](../img/generated/profile-building.png)

- **Zones:** hogging (red) and sagging (purple) zones on every panel, split by thin vertical lines. Where the cut-off falls inside the wall, a dotted line marks it and the wall beyond is hatched, not assessed.
- **Settlement:** each zone's chord dashed, and the deflection between the chord and the settlement filled, with the settlement limit.
- **Deflection from the chord:** each zone's Δ marked where it occurs, with Δ/L as 1/n.
- **Slope**, in mm/m, with the slope limit as ±1/500; **horizontal strain**, with each zone's average ε_h as a level line.
- **Tensile strain by zone:** each zone's total bending and diagonal strain as level lines, the one that governs thick, on the damage categories' bands, with the acceptable category's limit and the governing zone marked.

How to read it is on the [Buildings](../guides/buildings.md#the-figures) page.

## Options

`display_units=` changes the units of any kind of quantity: `length` (m), `displacement` (mm), `strain` (microstrain), `curvature` (1/km), `angle` (degree) and `slope` (mm/m). The example's second figure shows movement in inches:

![The same profile with movement in inches](../img/generated/profile-inches.png)

`axs=` draws into four axes you already have (five for a building check, six for a continuous-pipe check, eight for a jointed one), top to bottom, as `plt.subplots(4, 1, sharex=True)` returns them. The function returns `(fig, axs)`, so you can change anything matplotlib can before saving. See [`gs.plot.profile`](../reference/plot.md#garisenda.plot.profile).
