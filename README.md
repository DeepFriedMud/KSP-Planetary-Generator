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

The project is intentionally staged: atmosphere, terrain, biome, texture, moon, and
Parallax Continued generation are not implemented yet.

## Development

```shell
python -m pip install -e '.[dev]'
pytest
```
