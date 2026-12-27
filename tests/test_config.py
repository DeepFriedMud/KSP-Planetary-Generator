import json
from pathlib import Path

from ksp_planetary_generator.config import (
    TRACKING_MAX_ZOOM_RADIUS_FACTOR,
    render_kopernicus_config,
)
from ksp_planetary_generator.export import export_mod
from ksp_planetary_generator.generation import generate_system


def test_config_has_star_patch_and_planet_orbits():
    system = generate_system(42, planet_count=2)
    config = render_kopernicus_config(system)

    assert "@Kopernicus:FOR[GeneratedSystem]" in config
    assert "@Body[Sun]" in config
    assert "luminosity =" in config
    for planet in system.planets:
        assert f"name = {planet.name}" in config
        assert f"cacheFile = {system.name}/Cache/{planet.name}.bin" in config
        assert f"maxZoom = {planet.radius_m * TRACKING_MAX_ZOOM_RADIUS_FACTOR:.12g}" in config
        assert "referenceBody = Sun" in config
        assert "semiMajorAxis =" in config


def test_export_writes_installable_folder_and_seed_manifest(tmp_path: Path):
    system = generate_system(99, planet_count=1)
    config_path = export_mod(system, tmp_path)
    manifest_path = config_path.parent / "generation.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert config_path.is_file()
    assert config_path.parent.parent.name == "GameData"
    assert manifest["seed"] == 99
    assert manifest["planets"][0]["name"] == system.planets[0].name
    assert manifest["planets"][0]["orbital_period_days"] > 0
    assert manifest["planets"][0]["equilibrium_temperature_k"] > 0
    assert manifest["planets"][0]["bulk_density_kg_m3"] > 0
