"""Derived planetary quantities using simple, documented physical models."""

import math

from scipy.constants import G

ASTRONOMICAL_UNIT_M = 149_597_870_700.0
EARTH_EQUILIBRIUM_TEMPERATURE_K = 278.5
SECONDS_PER_DAY = 86_400.0


def orbital_period_s(
    semi_major_axis_m: float, primary_mass_kg: float, body_mass_kg: float
) -> float:
    """Return the two-body Keplerian period in seconds."""
    if not all(
        math.isfinite(value) and value > 0
        for value in (semi_major_axis_m, primary_mass_kg, body_mass_kg)
    ):
        raise ValueError("Orbital distance and masses must be positive.")
    return 2 * math.pi * math.sqrt(semi_major_axis_m**3 / (G * (primary_mass_kg + body_mass_kg)))


def orbital_velocity_m_s(
    semi_major_axis_m: float, primary_mass_kg: float, body_mass_kg: float
) -> float:
    """Return circular speed at the semimajor axis in real-world SI units."""
    if not all(
        math.isfinite(value) and value > 0
        for value in (semi_major_axis_m, primary_mass_kg, body_mass_kg)
    ):
        raise ValueError("Orbital distance and masses must be positive.")
    return math.sqrt(G * (primary_mass_kg + body_mass_kg) / semi_major_axis_m)


def hill_sphere_radius_m(
    planet_semi_major_axis_m: float,
    planet_eccentricity: float,
    planet_mass_kg: float,
    star_mass_kg: float,
) -> float:
    """Approximate the planet's instantaneous Hill radius."""
    if not all(
        math.isfinite(value) and value > 0
        for value in (planet_semi_major_axis_m, planet_mass_kg, star_mass_kg)
    ):
        raise ValueError("Orbital distance and masses must be positive.")
    if not math.isfinite(planet_eccentricity) or not 0 <= planet_eccentricity < 1:
        raise ValueError("Planet eccentricity must be in the range [0, 1).")
    return (
        planet_semi_major_axis_m
        * (1 - planet_eccentricity)
        * (planet_mass_kg / (3 * star_mass_kg)) ** (1 / 3)
    )


def fluid_roche_limit_m(
    primary_radius_m: float,
    primary_density_kg_m3: float,
    satellite_density_kg_m3: float,
) -> float:
    """Approximate a fluid-satellite Roche limit."""
    if not all(
        math.isfinite(value) and value > 0
        for value in (primary_radius_m, primary_density_kg_m3, satellite_density_kg_m3)
    ):
        raise ValueError("Radii and densities must be positive.")
    return primary_radius_m * (2 * primary_density_kg_m3 / satellite_density_kg_m3) ** (1 / 3)


def bulk_density_kg_m3(mass_kg: float, radius_m: float) -> float:
    """Return mean density for a spherical body in kg/m^3."""
    if not all(math.isfinite(value) and value > 0 for value in (mass_kg, radius_m)):
        raise ValueError("Mass and radius must be positive.")
    return mass_kg / ((4 / 3) * math.pi * radius_m**3)


def equilibrium_temperature_k(
    luminosity_solar: float,
    semi_major_axis_m: float,
    bond_albedo: float = 0.3,
) -> float:
    """Estimate blackbody equilibrium temperature with full heat redistribution."""
    if not all(
        math.isfinite(value) and value > 0 for value in (luminosity_solar, semi_major_axis_m)
    ):
        raise ValueError("Luminosity and orbital distance must be positive.")
    if not math.isfinite(bond_albedo) or not 0 <= bond_albedo < 1:
        raise ValueError("Bond albedo must be in the range [0, 1).")
    return (
        EARTH_EQUILIBRIUM_TEMPERATURE_K
        * luminosity_solar**0.25
        * math.sqrt(ASTRONOMICAL_UNIT_M / semi_major_axis_m)
        * ((1 - bond_albedo) / 0.7) ** 0.25
    )
