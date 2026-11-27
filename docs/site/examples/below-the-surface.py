import garisenda as gs

u = gs.units

tunnel = gs.sources.IdealizedTunnel(
    reference_point=(0, 0) * u.m,
    azimuth=0 * u.degree,
    diameter=6.0 * u.m,
    axis_depth=20.0 * u.m,
)

gas_main = gs.utilities.perpendicular_utility(
    tunnel,
    utility_id="Gas main",
    station=80 * u.m,
    start_offset=-25 * u.m,
    end_offset=25 * u.m,
    depth=8.0 * u.m,
    elevation_reference="axis",
    diameter=0.3 * u.m,
)

# Mair et al. (1993)'s width for clay: no arguments, its coefficients are the
# method.
clay = gs.sources.transverse_trough(
    tunnel,
    volume_loss=1.0 * u.percent,
    trough_width=gs.sources.mair_trough_width(),
    horizontal_movement=gs.sources.constant_volume(),
)
result = gs.movement_profile(gas_main, clay, spacing=1 * u.m)
print(result)
print()

fig, axs = gs.plot.cross_section(result)
fig.savefig("below-the-surface-cross-section.png", dpi=100)
fig, axs = gs.plot.profile(result)
fig.savefig("below-the-surface-profile.png", dpi=100)


# Oteo et al. (2003)'s width with your own k, i0 = k z0 at the surface,
# narrowing to zero at the invert, and theta: the trough's volume below the
# surface as a fraction of its volume at it.
def oteo(trough_width_parameter):
    source = gs.sources.transverse_trough(
        tunnel,
        volume_loss=1.0 * u.percent,
        trough_width=gs.sources.oteo_trough_width(
            trough_width_parameter=trough_width_parameter, depth_volume_ratio=0.9
        ),
        horizontal_movement=gs.sources.constant_volume(),
    )
    return gs.movement_profile(gas_main, source, spacing=1 * u.m)


table = gs.sweep(oteo, vary={"trough_width_parameter": [0.4, 0.5, 0.6]})
columns = ["trough_width_parameter", "largest_settlement"]
print(table[columns].to_string(index=False))
print()

# A sewer beside the bore, below its crown: flagged, not raised.
sewer = gs.utilities.perpendicular_utility(
    tunnel,
    utility_id="Sewer",
    station=80 * u.m,
    start_offset=5 * u.m,
    end_offset=25 * u.m,
    depth=18.5 * u.m,
    elevation_reference="axis",
    diameter=0.6 * u.m,
)
beside = gs.movement_profile(sewer, clay, spacing=1 * u.m)
for flag in beside.warnings:
    print(flag.reason)
fig, axs = gs.plot.cross_section(beside)
fig.savefig("below-the-surface-crown.png", dpi=100)

# Loganathan & Poulos (1998)'s closed form for clay: settlement and horizontal
# movement at any point outside the bore, below the crown too. The equivalent
# ground loss is a ground loss at the tunnel, not a surface volume loss.
elastic = gs.sources.loganathan_poulos(
    tunnel,
    equivalent_ground_loss=1.0 * u.percent,
    poisson_ratio=gs.presets.undrained_poisson_ratio(),
    limit_angle=gs.presets.clay_limit_angle(),
)
water_main = gs.utilities.perpendicular_utility(
    tunnel,
    utility_id="Water main",
    station=80 * u.m,
    start_offset=5 * u.m,
    end_offset=30 * u.m,
    depth=20.0 * u.m,
    elevation_reference="axis",
    diameter=0.3 * u.m,
)
deep = gs.movement_profile(water_main, elastic, spacing=1 * u.m)
print(deep)
fig, axs = gs.plot.cross_section(deep)
fig.savefig("below-the-surface-loganathan-poulos.png", dpi=100)
