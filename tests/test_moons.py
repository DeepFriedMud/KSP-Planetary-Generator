from ksp_planetary_generator.generation import generate_system
from ksp_planetary_generator.physics import (
    bulk_density_kg_m3,
    fluid_roche_limit_m,
    hill_sphere_radius_m,
)


def test_generated_moons_use_hill_and_roche_constraints():
    system = generate_system(2026, planet_count=4, moon_count_per_planet=3)
    system.validate()

    for planet in system.planets:
        hill_radius = hill_sphere_radius_m(
            planet.semi_major_axis_real_m,
            planet.eccentricity,
            planet.mass_real_kg,
            system.star.mass_real_kg,
        )
        planet_density = bulk_density_kg_m3(
            planet.mass_real_kg,
            planet.radius_real_m,
        )
        previous_apoapsis = planet.radius_real_m
        for moon in planet.moons:
            moon_density = bulk_density_kg_m3(
                moon.mass_real_kg,
                moon.radius_real_m,
            )
            roche_limit = fluid_roche_limit_m(
                planet.radius_real_m,
                planet_density,
                moon_density,
            )
            periapsis = moon.semi_major_axis_real_m * (1 - moon.eccentricity)
            apoapsis = moon.semi_major_axis_real_m * (1 + moon.eccentricity)
            assert periapsis > planet.radius_real_m
            assert periapsis > roche_limit
            assert periapsis > previous_apoapsis
            assert apoapsis < hill_radius * 0.5
            previous_apoapsis = apoapsis


def test_moon_free_generation_has_no_moons():
    system = generate_system(42, planet_count=3, moon_count_per_planet=0)

    assert all(not planet.moons for planet in system.planets)


def test_hill_sphere_and_roche_limit_are_positive():
    hill_radius = hill_sphere_radius_m(1.5e11, 0.05, 5.972e24, 1.98847e30)
    roche_limit = fluid_roche_limit_m(6.371e6, 5514, 3000)

    assert hill_radius > 0
    assert roche_limit > 0
