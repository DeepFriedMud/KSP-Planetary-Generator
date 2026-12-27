import json
from dataclasses import replace
from pathlib import Path

import pytest

from ksp_planetary_generator.config import (
    TRACKING_MAX_ZOOM_RADIUS_FACTOR,
    render_kopernicus_config,
)
from ksp_planetary_generator.export import export_mod
from ksp_planetary_generator.generation import generate_system
from ksp_planetary_generator.scale import (
    LENGTH_TO_KSP,
    mass_real_to_ksp_kg,
    orbital_distance_real_to_ksp_m,
    radius_real_to_ksp_m,
)
from ksp_planetary_generator.transitions import transition_distances_for_radius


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
        for moon in planet.moons:
            assert f"name = {moon.name}" in config
            assert f"referenceBody = {planet.name}" in config
            assert "Template\n        {\n            name = Mun" in config
            assert f"mass = {mass_real_to_ksp_kg(moon.mass_real_kg):.12g}" in config
            assert (
                f"semiMajorAxis = {orbital_distance_real_to_ksp_m(moon.semi_major_axis_real_m):.12g}"
                in config
            )


@pytest.mark.parametrize(
    ("radius_ksp_m", "fade_start_ksp_m", "fade_end_ksp_m"),
    [
        (160_000, 15_000, 50_000),
        (320_000, 30_000, 100_000),
        (600_000, 56_250, 187_500),
        (2_400_000, 225_000, 750_000),
        (8_000_000, 750_000, 2_500_000),
        (12_000_000, 1_125_000, 3_750_000),
    ],
)
def test_generated_planet_explicitly_configures_radius_scaled_transitions(
    radius_ksp_m: float, fade_start_ksp_m: float, fade_end_ksp_m: float
):
    system = generate_system(42, planet_count=1)
    planet = replace(
        system.planets[0],
        radius_real_m=radius_ksp_m / LENGTH_TO_KSP,
        moons=(),
    )
    system = replace(system, planets=(planet,))
    config = render_kopernicus_config(system)
    transitions = transition_distances_for_radius(radius_ksp_m)
    planet_config = config.split(f"name = {planet.name}", 1)[1]
    properties_config = planet_config.split("ScaledVersion", 1)[0]
    scaled_version_config = planet_config.split("ScaledVersion", 1)[1].split("Orbit", 1)[0]
    pqs_config = planet_config.split("PQS", 1)[1]

    assert f"maxZoom = {radius_ksp_m * TRACKING_MAX_ZOOM_RADIUS_FACTOR:.12g}" in properties_config
    assert f"fadeStart = {fade_start_ksp_m:.12g}" in scaled_version_config
    assert f"fadeEnd = {fade_end_ksp_m:.12g}" in scaled_version_config
    assert f"fadeStart = {transitions.pqs_fade_start_ksp_m:.12g}" in pqs_config
    assert f"fadeEnd = {transitions.pqs_fade_end_ksp_m:.12g}" in pqs_config
    assert f"deactivateAltitude = {transitions.pqs_deactivate_altitude_ksp_m:.12g}" in pqs_config
    assert "maxZoom" not in scaled_version_config
    assert transitions.scaled_fade_end_ksp_m / transitions.scaled_fade_start_ksp_m == pytest.approx(
        100_000 / 30_000
    )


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
    assert "moons" in exported
