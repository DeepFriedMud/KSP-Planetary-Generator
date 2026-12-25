"""Write a KSP GameData mod folder and a reproducibility manifest."""

import json
from pathlib import Path

from .config import render_kopernicus_config
from .models import StellarSystem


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
            "mass_kg": system.star.mass_kg,
            "radius_m": system.star.radius_m,
            "luminosity_solar": system.star.luminosity_solar,
        },
        "planets": [
            {
                "name": planet.name,
                "mass_kg": planet.mass_kg,
                "radius_m": planet.radius_m,
                "semi_major_axis_m": planet.semi_major_axis_m,
                "eccentricity": planet.eccentricity,
            }
            for planet in system.planets
        ],
        "models": {
            "stellar_mass_range_solar": [0.1, 1.5],
            "stellar_radius_relation": "M^0.8 below 1 solar mass, otherwise M^0.57",
            "stellar_luminosity_relation": "0.23*M^2.3 below 0.43 solar masses, otherwise M^4",
            "planet_surface_gravity": "sampled in Earth-gravity units",
            "orbital_spacing": "adjacent semi-major axes separated by a random factor of 1.55–2.0",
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
