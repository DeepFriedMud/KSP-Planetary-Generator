import pytest

from ksp_planetary_generator.physics import (
    ASTRONOMICAL_UNIT_M,
    bulk_density_kg_m3,
    equilibrium_temperature_k,
    orbital_period_s,
)


def test_earth_orbit_period_is_one_year():
    period_days = orbital_period_s(ASTRONOMICAL_UNIT_M, 1.98847e30, 5.9722e24) / 86_400

    assert period_days == pytest.approx(365.25, rel=0.002)


def test_earth_equilibrium_temperature_uses_documented_reference():
    assert equilibrium_temperature_k(1, ASTRONOMICAL_UNIT_M) == pytest.approx(278.5)


def test_bulk_density_is_derived_from_spherical_volume():
    density = bulk_density_kg_m3(1, 1)

    assert density == pytest.approx(3 / (4 * 3.141592653589793))


def test_equilibrium_temperature_rejects_invalid_albedo():
    with pytest.raises(ValueError, match="Bond albedo"):
        equilibrium_temperature_k(1, ASTRONOMICAL_UNIT_M, bond_albedo=1)
