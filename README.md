# KSP-Planetary-Generator

A seeded Python generator for approximate planetary systems for Kerbal Space Program 1.
The first version creates a single star with planets and exports a Kopernicus config into
a `GameData` mod folder.

## Requirements

- Python 3.11 or newer
- NumPy and SciPy
- KSP 1.12.5 with Kopernicus to load generated configs

## Generate a system

From the repository root:

```shell
python -m pip install -e .
python -m ksp_planetary_generator.cli --seed 42 --planets 5 --output ./GeneratedSystemMod
```

The output contains `GameData/<name>/<name>.cfg`, a generation manifest, and install notes.
Copy the generated `GameData/<name>` folder into the KSP installation's `GameData` directory.
Generated planets use `Duna` as a Kopernicus template for basic planetary visuals and terrain.
Their Kopernicus `maxZoom` is set from their generated radius so Tracking Station and Map View
zoom limits scale with body size rather than relying on template defaults.

### Scaled-space and terrain transitions

The generator now explicitly overrides Duna's inherited transition altitudes. The
[Kittopia stock Duna dump](https://github.com/Kopernicus/kittopia-dumps/blob/67cabde0a62b442e2b37afb7090e21832b450b73/Configs/Duna.cfg)
reports radius `320000 m`, `ScaledVersion.fadeStart = 30000 m`, and
`ScaledVersion.fadeEnd = 100000 m`. Because those fixed distances cover a much smaller
fraction of a larger generated world's radius, the scaled-space/PQS handoff can look wrong.
Kopernicus 1.12.0-257's
[ScaledVersion loader](https://github.com/Kopernicus/Kopernicus/blob/release-257/src/Kopernicus/Configuration/ScaledVersionLoader.cs)
assigns these values to the scaled-space fader.
Kopernicus's [template loader](https://github.com/Kopernicus/Kopernicus/blob/release-257/src/Kopernicus/Configuration/TemplateLoader.cs)
clones Duna's scaled body and PQS; the previous generated config did not override the fade
values. Duna's `type = Atmospheric`, `sphericalModel = False`, `deferMesh = False`,
`invisible = False`, material, and other visual settings therefore remain inherited.

For each body, the generator scales Duna's fade altitudes by
`generated_radius_ksp_m / 320000`, where `generated_radius_ksp_m` is the exported KSP radius.
This preserves the transition's fractional altitude above the surface and the ratio between
its start and end. A fixed `x10` happens to match a planet with a KSP radius of `3200 km`;
the proportional rule gives `x7.5` at `2400 km` and `x25` at `8000 km`, rather than applying
the same multiplier to every generated body. For consistency, the related inherited
PQS transition settings are scaled by the same factor: the Duna dump gives PQS
`fadeStart = 50000 m`, `fadeEnd = 110000 m`, and `deactivateAltitude = 120000 m`;
Kopernicus's [PQS loader](https://github.com/Kopernicus/Kopernicus/blob/release-257/src/Kopernicus/Configuration/PQSLoader.cs)
notes that these fades should approximately line up with the ScaledVersion fades.

This is deliberately independent of `Properties.maxZoom`, which remains `1.3 * generated
KSP radius` and controls Tracking Station/Map View zoom limits. To tune the visual behavior,
adjust the Duna baseline constants in `transitions.py` after testing in KSP; keep PQS fades
and its deactivation altitude aligned with the scaled-space interval.
Kopernicus 1.12.0-257's [Properties loader](https://github.com/Kopernicus/Kopernicus/blob/release-257/src/Kopernicus/Configuration/PropertiesLoader.cs)
documents `maxZoom` as the Tracking Station/Map View zoom limit, and its
[runtime camera code](https://github.com/Kopernicus/Kopernicus/blob/release-257/src/Kopernicus/RuntimeUtility/RuntimeUtility.cs)
applies that value to the planetarium camera's minimum distance.

The Duna numbers above come from the public Kittopia stock dump; it is a reference dump,
not the resolved ModuleManager cache from a particular installed game. Other installed
patches may change those inherited values, so compare against the local `ModuleManager`
cache if it differs.

The initial exporter patches the stock `Sun` body and adds planets orbiting it. It does not
remove or rearrange the stock planets, so use a clean test save and expect the stock system
to remain present. A later milestone will support isolated custom primaries and full system
replacement.

## Current generation assumptions

The generator stores and computes source physical properties in real-world SI units. At
Kopernicus export, it applies the configured KSP scale: lengths and orbital distances 1:10,
masses 1:100, and time 1:1. Thus Earth-like radius and mass export as about 637.1 km and
`5.972e22 kg`. The star's radius and mass use the same conversion. Eccentricity and orbital
angles are dimensionless and unchanged.

The manifest distinguishes `real` from `ksp` values. Volume is converted by the cube of
the length factor, and density is recalculated from converted mass and volume (10 times the
real density). Surface gravity is recalculated from converted KSP mass and radius, preserving
the real value under these factors. Orbital velocity and Keplerian period are recalculated
from converted distances and masses rather than copied: circular speed at the semimajor axis
is lower, and periods are about 0.316 times the real-system period. Rotation periods keep
their seconds unchanged. Temperatures in the manifest remain real-world blackbody estimates.

All stored physical quantities use SI units. Stellar mass is sampled from 0.1–1.5 solar
masses; radius uses `M^0.8` below one solar mass and `M^0.57` above it. Luminosity uses
`0.23*M^2.3` below 0.43 solar masses and `M^4` otherwise. Planets receive sampled radii,
surface gravities, low eccentricities, and separated orbits. These are broad generation
priors, not precision stellar evolution or planet-formation models. Each run exports its
seed, assumptions, derived surface gravity and bulk density, Keplerian orbital period and
orbital velocity, and blackbody equilibrium temperature estimate to `generation.json`.
The temperature estimate assumes Bond albedo 0.3 and uniform heat redistribution; it is not
a climate or habitability prediction.

### Generated moons

Use `--max-moons` to set the maximum random moon count per planet (0–4). The seeded
generator produces 0–`max-moons` moons for each planet. Moon radii, densities, and masses
are sampled in real SI units. Each moon orbit is placed outside a fluid Roche estimate and
2.5 planet radii, then constrained to less than 45% of the planet's Hill sphere. Adjacent
moon orbits are separated and moon eccentricities are kept low. Generated moons use the Mun
template, KSP-scale properties and orbits, separate radius-scaled visual transitions, and
tidally locked rotation periods equal to their generated orbital periods.

The manifest records each moon's `real` and `ksp` values and the parent planet's real and
KSP Hill sphere radius. Hill sphere and Roche calculations are generation constraints, not
guarantees of long-term n-body stability.

The project is intentionally staged: atmosphere, terrain, biome, texture, and Parallax
Continued generation are not implemented yet.

## Development

```shell
python -m pip install -e '.[dev]'
pytest
```
