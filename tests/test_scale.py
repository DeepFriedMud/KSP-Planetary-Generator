import pytest

from ksp_planetary_generator.physics import orbital_period_s, orbital_velocity_m_s
from ksp_planetary_generator.scale import (
    LENGTH_TO_KSP,
    MASS_TO_KSP,
    ORBITAL_DISTANCE_TO_KSP,
    TIME_TO_KSP,
    VOLUME_TO_KSP,
    density_ksp_kg_m3,
    density_real_to_ksp_kg_m3,
    mass_real_to_ksp_kg,
    orbital_distance_real_to_ksp_m,
    orbital_period_ksp_s,
    orbital_velocity_ksp_m_s,
    radius_real_to_ksp_m,
    surface_gravity_ksp_m_s2,
    time_real_to_ksp_s,
    volume_ksp_m3,
    volume_real_to_ksp_m3,
)

EARTH_MASS_KG = 5.972e24
EARTH_RADIUS_M = 6.371e6
SUN_MASS_KG = 1.98847e30
AU_M = 149_597_870_700.0


def test_documented_mass_length_and_orbit_conversions():
    assert radius_real_to_ksp_m(EARTH_RADIUS_M) == pytest.approx(637_100)
    assert orbital_distance_real_to_ksp_m(AU_M) == pytest.approx(AU_M / 10)
    assert mass_real_to_ksp_kg(EARTH_MASS_KG) == pytest.approx(5.972e22)
    assert volume_real_to_ksp_m3(1e9) == pytest.approx(1e6)
    assert time_real_to_ksp_s(123.4) == pytest.approx(123.4)
    assert LENGTH_TO_KSP == ORBITAL_DISTANCE_TO_KSP == 0.1
    assert MASS_TO_KSP == 0.01
    assert VOLUME_TO_KSP == pytest.approx(0.001)
    assert TIME_TO_KSP == 1


def test_density_and_surface_gravity_follow_converted_mass_and_radius():
    density_real = 5_500.0
    assert density_real_to_ksp_kg_m3(density_real) == pytest.approx(55_000)

    gravity_ksp = surface_gravity_ksp_m_s2(EARTH_MASS_KG, EARTH_RADIUS_M)
    gravity_real = 6.67430e-11 * EARTH_MASS_KG / EARTH_RADIUS_M**2
    assert gravity_ksp == pytest.approx(gravity_real)
    earth_density_real = EARTH_MASS_KG / ((4 / 3) * 3.141592653589793 * EARTH_RADIUS_M**3)
    assert density_ksp_kg_m3(EARTH_MASS_KG, EARTH_RADIUS_M) == pytest.approx(
        density_real_to_ksp_kg_m3(earth_density_real)
    )
    assert volume_ksp_m3(EARTH_RADIUS_M) == pytest.approx(
        (4 / 3) * 3.141592653589793 * radius_real_to_ksp_m(EARTH_RADIUS_M) ** 3
    )


def test_ksp_orbital_period_and_velocity_are_recalculated():
    period_real = orbital_period_s(AU_M, SUN_MASS_KG, EARTH_MASS_KG)
    period_ksp = orbital_period_ksp_s(AU_M, SUN_MASS_KG, EARTH_MASS_KG)
    velocity_ksp = orbital_velocity_ksp_m_s(AU_M, SUN_MASS_KG, EARTH_MASS_KG)
    velocity_real = orbital_velocity_m_s(AU_M, SUN_MASS_KG, EARTH_MASS_KG)

    assert period_real / 86_400 == pytest.approx(365.25, rel=0.002)
    assert period_ksp == pytest.approx(period_real * (0.1**1.5 / 0.01**0.5))
    assert velocity_ksp > 0
    assert velocity_ksp < 30_000
    assert velocity_ksp == pytest.approx(velocity_real * (0.01 / 0.1) ** 0.5)
