"""Seeded, approximate stellar-system generation."""

import math
import re

import numpy as np
from scipy.constants import G

from .models import Planet, Star, StellarSystem
from .physics import ASTRONOMICAL_UNIT_M

SOLAR_MASS_KG = 1.98847e30
SOLAR_RADIUS_M = 6.957e8
EARTH_RADIUS_M = 6.371e6
EARTH_GRAVITY_M_S2 = 9.80665
SECONDS_PER_DAY = 86_400.0


def generate_system(
    seed: int,
    planet_count: int = 5,
    system_name: str = "GeneratedSystem",
) -> StellarSystem:
    """Generate an approximate, reproducible single-star planetary system."""
    if not 1 <= planet_count <= 8:
        raise ValueError("planet_count must be between 1 and 8.")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", system_name):
        raise ValueError(
            "system_name must start with an ASCII letter and contain only letters, digits, or underscores."
        )

    rng = np.random.default_rng(seed)
    star_mass_solar = float(np.exp(rng.uniform(math.log(0.1), math.log(1.5))))
    star_radius_solar = star_mass_solar**0.8 if star_mass_solar <= 1 else star_mass_solar**0.57
    luminosity_solar = 0.23 * star_mass_solar**2.3 if star_mass_solar < 0.43 else star_mass_solar**4
    star = Star(
        name="Sun",
        mass_real_kg=star_mass_solar * SOLAR_MASS_KG,
        radius_real_m=star_radius_solar * SOLAR_RADIUS_M,
        luminosity_solar=luminosity_solar,
        rotation_period_real_s=float(rng.uniform(1, 30) * SECONDS_PER_DAY),
    )

    planets = []
    semi_major_axis_au = float(rng.uniform(0.08, 0.2) * math.sqrt(luminosity_solar))
    for index in range(planet_count):
        if index:
            semi_major_axis_au *= float(rng.uniform(1.55, 2.0))

        radius_m = float(np.exp(rng.uniform(math.log(0.35), math.log(2.2)))) * EARTH_RADIUS_M
        surface_gravity = float(rng.uniform(0.35, 1.6)) * EARTH_GRAVITY_M_S2
        mass_kg = surface_gravity * radius_m**2 / G
        planets.append(
            Planet(
                name=f"{system_name}Planet{index + 1:02d}",
                mass_real_kg=mass_kg,
                radius_real_m=radius_m,
                semi_major_axis_real_m=semi_major_axis_au * ASTRONOMICAL_UNIT_M,
                eccentricity=float(rng.uniform(0.0, 0.08)),
                inclination_deg=float(rng.uniform(0.0, 5.0)),
                argument_of_periapsis_deg=float(rng.uniform(0.0, 360.0)),
                mean_anomaly_deg=float(rng.uniform(0.0, 360.0)),
                rotation_period_real_s=float(rng.uniform(0.25, 5.0) * SECONDS_PER_DAY),
            )
        )

    system = StellarSystem(system_name, seed, star, tuple(planets))
    system.validate()
    return system
