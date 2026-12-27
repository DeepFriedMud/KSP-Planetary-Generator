"""Seeded, approximate stellar-system generation."""

import math
import re

import numpy as np
from scipy.constants import G

from .models import Moon, Planet, Star, StellarSystem
from .physics import (
    ASTRONOMICAL_UNIT_M,
    bulk_density_kg_m3,
    fluid_roche_limit_m,
    hill_sphere_radius_m,
    orbital_period_s,
)

SOLAR_MASS_KG = 1.98847e30
SOLAR_RADIUS_M = 6.957e8
EARTH_RADIUS_M = 6.371e6
EARTH_GRAVITY_M_S2 = 9.80665
SECONDS_PER_DAY = 86_400.0


def generate_system(
    seed: int,
    planet_count: int = 5,
    system_name: str = "GeneratedSystem",
    moon_count_per_planet: int = 2,
) -> StellarSystem:
    """Generate an approximate, reproducible single-star planetary system."""
    if not 1 <= planet_count <= 8:
        raise ValueError("planet_count must be between 1 and 8.")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", system_name):
        raise ValueError(
            "system_name must start with an ASCII letter and contain only letters, digits, or underscores."
        )
    if not 0 <= moon_count_per_planet <= 4:
        raise ValueError("moon_count_per_planet must be between 0 and 4.")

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
        planet = Planet(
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
        moon_count = int(rng.integers(0, moon_count_per_planet + 1))
        planet_moons = []
        if moon_count:
            hill_radius = hill_sphere_radius_m(
                planet.semi_major_axis_real_m,
                planet.eccentricity,
                planet.mass_real_kg,
                star.mass_real_kg,
            )
            planet_density = bulk_density_kg_m3(
                planet.mass_real_kg,
                planet.radius_real_m,
            )
            previous_semi_major_axis = 0.0
            previous_moon_apoapsis = 0.0
            for moon_index in range(moon_count):
                moon_radius = (
                    float(np.exp(rng.uniform(math.log(0.02), math.log(0.22))))
                    * planet.radius_real_m
                )
                moon_density = float(rng.uniform(1800, 5500))
                moon_mass = moon_density * (4 / 3) * math.pi * moon_radius**3
                roche_limit = fluid_roche_limit_m(
                    planet.radius_real_m,
                    planet_density,
                    moon_density,
                )
                minimum_distance = max(planet.radius_real_m * 2.5, roche_limit * 1.15)
                maximum_distance = hill_radius * 0.45
                if minimum_distance >= maximum_distance:
                    break

                if moon_index == 0:
                    desired_fraction = float(rng.uniform(0.08, 0.18))
                    moon_semi_major_axis = max(
                        minimum_distance,
                        hill_radius * desired_fraction,
                    )
                else:
                    spacing_factor = float(rng.uniform(1.50, 1.85))
                    moon_semi_major_axis = min(
                        previous_semi_major_axis * spacing_factor,
                        maximum_distance * 0.95,
                    )
                moon_semi_major_axis = min(
                    moon_semi_major_axis,
                    maximum_distance,
                )

                moon_eccentricity = float(rng.uniform(0.0, 0.05))
                moon_periapsis = moon_semi_major_axis * (1 - moon_eccentricity)
                if moon_periapsis <= minimum_distance:
                    moon_semi_major_axis = minimum_distance / (1 - moon_eccentricity)
                if (
                    previous_moon_apoapsis > 0
                    and moon_semi_major_axis * (1 - moon_eccentricity) <= previous_moon_apoapsis
                ):
                    moon_semi_major_axis = previous_moon_apoapsis * 1.15 / (1 - moon_eccentricity)
                if moon_semi_major_axis * (1 + moon_eccentricity) >= hill_radius * 0.45:
                    break
                moon_period = orbital_period_s(
                    moon_semi_major_axis,
                    planet.mass_real_kg,
                    moon_mass,
                )
                moon_name = f"{planet.name}Moon{moon_index + 1:02d}"
                planet_moons.append(
                    Moon(
                        name=moon_name,
                        mass_real_kg=moon_mass,
                        radius_real_m=moon_radius,
                        semi_major_axis_real_m=moon_semi_major_axis,
                        eccentricity=moon_eccentricity,
                        inclination_deg=float(rng.uniform(0.0, 8.0)),
                        argument_of_periapsis_deg=float(rng.uniform(0.0, 360.0)),
                        mean_anomaly_deg=float(rng.uniform(0.0, 360.0)),
                        rotation_period_real_s=moon_period,
                        tidally_locked=True,
                    )
                )
                previous_semi_major_axis = moon_semi_major_axis
                previous_moon_apoapsis = moon_semi_major_axis * (1 + moon_eccentricity)

        planet = Planet(
            name=planet.name,
            mass_real_kg=planet.mass_real_kg,
            radius_real_m=planet.radius_real_m,
            semi_major_axis_real_m=planet.semi_major_axis_real_m,
            eccentricity=planet.eccentricity,
            inclination_deg=planet.inclination_deg,
            argument_of_periapsis_deg=planet.argument_of_periapsis_deg,
            mean_anomaly_deg=planet.mean_anomaly_deg,
            rotation_period_real_s=planet.rotation_period_real_s,
            moons=tuple(planet_moons),
        )
        planets.append(planet)

    system = StellarSystem(system_name, seed, star, tuple(planets))
    system.validate()
    return system
