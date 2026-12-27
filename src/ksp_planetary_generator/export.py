"""Write a KSP GameData mod folder and a reproducibility manifest."""

import json
import math
from pathlib import Path

from .config import TRACKING_MAX_ZOOM_RADIUS_FACTOR, render_kopernicus_config
from .models import StellarSystem
from .physics import (
    SECONDS_PER_DAY,
    bulk_density_kg_m3,
    equilibrium_temperature_k,
    hill_sphere_radius_m,
    orbital_period_s,
    orbital_velocity_m_s,
)
from .scale import (
    LENGTH_TO_KSP,
    MASS_TO_KSP,
    ORBITAL_DISTANCE_TO_KSP,
    TIME_TO_KSP,
    VOLUME_TO_KSP,
    density_ksp_kg_m3,
    mass_real_to_ksp_kg,
    orbital_distance_real_to_ksp_m,
    orbital_period_ksp_s,
    orbital_velocity_ksp_m_s,
    radius_real_to_ksp_m,
    surface_gravity_ksp_m_s2,
    volume_ksp_m3,
)


def export_mod(system: StellarSystem, output_dir: Path) -> Path:
    system.validate()
    mod_dir = output_dir / "GameData" / system.name
    mod_dir.mkdir(parents=True, exist_ok=True)
    (mod_dir / "Cache").mkdir(exist_ok=True)
    config_path = mod_dir / f"{system.name}.cfg"
    config_path.write_text(render_kopernicus_config(system), encoding="utf-8")

    manifest = {
        "generator": "KSP-Planetary-Generator",
        "seed": system.seed,
        "system": system.name,
        "star": {
            "name": system.star.name,
            "real": {
                "mass_kg": system.star.mass_real_kg,
                "radius_m": system.star.radius_real_m,
                "rotation_period_s": system.star.rotation_period_real_s,
            },
            "ksp": {
                "mass_kg": mass_real_to_ksp_kg(system.star.mass_real_kg),
                "radius_m": radius_real_to_ksp_m(system.star.radius_real_m),
                "rotation_period_s": system.star.rotation_period_real_s,
            },
            "luminosity_solar": system.star.luminosity_solar,
        },
        "planets": [
            {
                "name": planet.name,
                "eccentricity": planet.eccentricity,
                "hill_sphere_real_m": hill_sphere_radius_m(
                    planet.semi_major_axis_real_m,
                    planet.eccentricity,
                    planet.mass_real_kg,
                    system.star.mass_real_kg,
                ),
                "hill_sphere_ksp_m": orbital_distance_real_to_ksp_m(
                    hill_sphere_radius_m(
                        planet.semi_major_axis_real_m,
                        planet.eccentricity,
                        planet.mass_real_kg,
                        system.star.mass_real_kg,
                    )
                ),
                "moons": [
                    {
                        "name": moon.name,
                        "real": {
                            "mass_kg": moon.mass_real_kg,
                            "radius_m": moon.radius_real_m,
                            "semi_major_axis_m": moon.semi_major_axis_real_m,
                            "eccentricity": moon.eccentricity,
                            "rotation_period_s": moon.rotation_period_real_s,
                        },
                        "ksp": {
                            "mass_kg": mass_real_to_ksp_kg(moon.mass_real_kg),
                            "radius_m": radius_real_to_ksp_m(moon.radius_real_m),
                            "semi_major_axis_m": orbital_distance_real_to_ksp_m(
                                moon.semi_major_axis_real_m
                            ),
                            "eccentricity": moon.eccentricity,
                            "rotation_period_s": moon.rotation_period_real_s,
                        },
                        "tidally_locked": moon.tidally_locked,
                    }
                    for moon in planet.moons
                ],
                "real": {
                    "mass_kg": planet.mass_real_kg,
                    "radius_m": planet.radius_real_m,
                    "volume_m3": (4 / 3) * math.pi * planet.radius_real_m**3,
                    "density_kg_m3": bulk_density_kg_m3(planet.mass_real_kg, planet.radius_real_m),
                    "surface_gravity_m_s2": planet.surface_gravity_real_m_s2,
                    "semi_major_axis_m": planet.semi_major_axis_real_m,
                    "rotation_period_s": planet.rotation_period_real_s,
                    "orbital_period_s": orbital_period_s(
                        planet.semi_major_axis_real_m,
                        system.star.mass_real_kg,
                        planet.mass_real_kg,
                    ),
                    "orbital_period_days": orbital_period_s(
                        planet.semi_major_axis_real_m,
                        system.star.mass_real_kg,
                        planet.mass_real_kg,
                    )
                    / SECONDS_PER_DAY,
                    "orbital_velocity_m_s": orbital_velocity_m_s(
                        planet.semi_major_axis_real_m,
                        system.star.mass_real_kg,
                        planet.mass_real_kg,
                    ),
                    "equilibrium_temperature_k": equilibrium_temperature_k(
                        system.star.luminosity_solar, planet.semi_major_axis_real_m
                    ),
                },
                "ksp": {
                    "mass_kg": mass_real_to_ksp_kg(planet.mass_real_kg),
                    "radius_m": radius_real_to_ksp_m(planet.radius_real_m),
                    "volume_m3": volume_ksp_m3(planet.radius_real_m),
                    "density_kg_m3": density_ksp_kg_m3(planet.mass_real_kg, planet.radius_real_m),
                    "surface_gravity_m_s2": surface_gravity_ksp_m_s2(
                        planet.mass_real_kg, planet.radius_real_m
                    ),
                    "semi_major_axis_m": orbital_distance_real_to_ksp_m(
                        planet.semi_major_axis_real_m
                    ),
                    "rotation_period_s": planet.rotation_period_real_s,
                    "orbital_period_s": orbital_period_ksp_s(
                        planet.semi_major_axis_real_m,
                        system.star.mass_real_kg,
                        planet.mass_real_kg,
                    ),
                    "orbital_period_days": orbital_period_ksp_s(
                        planet.semi_major_axis_real_m,
                        system.star.mass_real_kg,
                        planet.mass_real_kg,
                    )
                    / SECONDS_PER_DAY,
                    "orbital_velocity_m_s": orbital_velocity_ksp_m_s(
                        planet.semi_major_axis_real_m,
                        system.star.mass_real_kg,
                        planet.mass_real_kg,
                    ),
                },
            }
            for planet in system.planets
        ],
        "models": {
            "stellar_mass_range_solar": [0.1, 1.5],
            "stellar_radius_relation": "M^0.8 below 1 solar mass, otherwise M^0.57",
            "stellar_luminosity_relation": "0.23*M^2.3 below 0.43 solar masses, otherwise M^4",
            "planet_surface_gravity": "sampled in Earth-gravity units",
            "orbital_spacing": "adjacent semi-major axes separated by a random factor of 1.55–2.0",
            "orbital_period": "two-body Keplerian period",
            "equilibrium_temperature": "blackbody estimate; Bond albedo 0.3 and full heat redistribution",
            "tracking_station_zoom": (
                f"maxZoom set to {TRACKING_MAX_ZOOM_RADIUS_FACTOR} times body radius in meters"
            ),
            "scale_conversion": {
                "length_to_ksp": LENGTH_TO_KSP,
                "orbital_distance_to_ksp": ORBITAL_DISTANCE_TO_KSP,
                "mass_to_ksp": MASS_TO_KSP,
                "volume_to_ksp": VOLUME_TO_KSP,
                "time_to_ksp": TIME_TO_KSP,
                "density": "recalculated from converted mass and volume (10x real density)",
                "surface_gravity": "recalculated from converted mass and radius",
                "orbital_velocity": "circular velocity recalculated from converted mass and distance",
                "orbital_period": "Keplerian period recalculated from converted mass and distance",
            },
        },
    }
    (mod_dir / "generation.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (mod_dir / "README.txt").write_text(
        f"Install this folder by copying GameData/{system.name} into your KSP GameData folder.\n"
        "Requires KSP 1.12.5 and Kopernicus. This initial exporter patches the stock Sun "
        "and adds template-based planets; install it in a clean test save because the "
        "stock Kerbol system is not removed or re-laid out.\n",
        encoding="utf-8",
    )
    return config_path
