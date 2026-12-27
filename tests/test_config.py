import json
from pathlib import Path

import pytest

from ksp_planetary_generator.config import (
    TRACKING_MAX_ZOOM_RADIUS_FACTOR,
    render_kopernicus_config,
)
from ksp_planetary_generator.export import export_mod
from ksp_planetary_generator.generation import generate_system
from ksp_planetary_generator.scale import (
    mass_real_to_ksp_kg,
    orbital_distance_real_to_ksp_m,
    radius_real_to_ksp_m,
)


def test_config_has_star_patch_and_planet_orbits():
    system = generate_system(42, planet_count=2)
    config = render_kopernicus_config(system)

    assert "@Kopernicus:FOR[GeneratedSystem]" in config
    assert "@Body[Sun]" in config
    assert "luminosity =" in config
    assert f"radius = {radius_real_to_ksp_m(system.star.radius_real_m):.12g}" in config
    assert f"mass = {mass_real_to_ksp_kg(system.star.mass_real_kg):.12g}" in config
    for planet in system.planets:
        assert f"name = {planet.name}" in config
        assert f"cacheFile = {system.name}/Cache/{planet.name}.bin" in config
        radius_ksp_m = radius_real_to_ksp_m(planet.radius_real_m)
        assert f"radius = {radius_ksp_m:.12g}" in config
        assert f"mass = {mass_real_to_ksp_kg(planet.mass_real_kg):.12g}" in config
        assert (
            f"semiMajorAxis = {orbital_distance_real_to_ksp_m(planet.semi_major_axis_real_m):.12g}"
            in config
        )
        assert f"maxZoom = {radius_ksp_m * TRACKING_MAX_ZOOM_RADIUS_FACTOR:.12g}" in config
        assert "referenceBody = Sun" in config


def test_export_writes_installable_folder_and_seed_manifest(tmp_path: Path):
    system = generate_system(99, planet_count=1)
    config_path = export_mod(system, tmp_path)
    manifest_path = config_path.parent / "generation.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert config_path.is_file()
    assert config_path.parent.parent.name == "GameData"
    assert manifest["seed"] == 99
    exported = manifest["planets"][0]
    assert exported["name"] == system.planets[0].name
    assert exported["real"]["orbital_period_days"] > 0
    assert exported["ksp"]["orbital_period_days"] > 0
    assert exported["real"]["equilibrium_temperature_k"] > 0
    assert exported["real"]["density_kg_m3"] > 0
    assert exported["ksp"]["density_kg_m3"] == pytest.approx(exported["real"]["density_kg_m3"] * 10)
    assert exported["real"]["orbital_velocity_m_s"] > exported["ksp"]["orbital_velocity_m_s"]
    assert exported["ksp"]["surface_gravity_m_s2"] == pytest.approx(
        exported["real"]["surface_gravity_m_s2"]
    )
