"""Conversions between real SI values and the approximate KSP system scale."""

import math

from scipy.constants import G

LENGTH_TO_KSP = 0.1
ORBITAL_DISTANCE_TO_KSP = 0.1
MASS_TO_KSP = 0.01
TIME_TO_KSP = 1.0
VOLUME_TO_KSP = LENGTH_TO_KSP**3


def _positive_finite(value: float, description: str) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{description} must be finite and positive.")
    return value


def length_real_to_ksp_m(length_real_m: float) -> float:
    return _positive_finite(length_real_m, "Length") * LENGTH_TO_KSP


def radius_real_to_ksp_m(radius_real_m: float) -> float:
    return length_real_to_ksp_m(radius_real_m)


def orbital_distance_real_to_ksp_m(distance_real_m: float) -> float:
    return _positive_finite(distance_real_m, "Orbital distance") * ORBITAL_DISTANCE_TO_KSP


def mass_real_to_ksp_kg(mass_real_kg: float) -> float:
    return _positive_finite(mass_real_kg, "Mass") * MASS_TO_KSP


def volume_real_to_ksp_m3(volume_real_m3: float) -> float:
    return _positive_finite(volume_real_m3, "Volume") * VOLUME_TO_KSP


def volume_ksp_m3(radius_real_m: float) -> float:
    """Recalculate spherical volume from the converted KSP radius."""
    radius_ksp_m = radius_real_to_ksp_m(radius_real_m)
    return (4 / 3) * math.pi * radius_ksp_m**3


def density_real_to_ksp_kg_m3(density_real_kg_m3: float) -> float:
    return _positive_finite(density_real_kg_m3, "Density") * MASS_TO_KSP / VOLUME_TO_KSP


def density_ksp_kg_m3(mass_real_kg: float, radius_real_m: float) -> float:
    """Recalculate density using converted mass and spherical volume."""
    mass_ksp_kg = mass_real_to_ksp_kg(mass_real_kg)
    return mass_ksp_kg / volume_ksp_m3(radius_real_m)


def time_real_to_ksp_s(time_real_s: float) -> float:
    return _positive_finite(time_real_s, "Time") * TIME_TO_KSP


def surface_gravity_ksp_m_s2(mass_real_kg: float, radius_real_m: float) -> float:
    """Recalculate gravity using the converted KSP mass and radius."""
    mass_ksp_kg = mass_real_to_ksp_kg(mass_real_kg)
    radius_ksp_m = radius_real_to_ksp_m(radius_real_m)
    return G * mass_ksp_kg / radius_ksp_m**2


def orbital_velocity_ksp_m_s(
    semi_major_axis_real_m: float, primary_mass_real_kg: float, body_mass_real_kg: float
) -> float:
    """Calculate circular speed at the converted semimajor axis in KSP units."""
    distance_ksp_m = orbital_distance_real_to_ksp_m(semi_major_axis_real_m)
    primary_mass_ksp_kg = mass_real_to_ksp_kg(primary_mass_real_kg)
    body_mass_ksp_kg = mass_real_to_ksp_kg(body_mass_real_kg)
    return math.sqrt(G * (primary_mass_ksp_kg + body_mass_ksp_kg) / distance_ksp_m)


def orbital_period_ksp_s(
    semi_major_axis_real_m: float, primary_mass_real_kg: float, body_mass_real_kg: float
) -> float:
    """Recalculate the Keplerian period from converted distance and masses."""
    distance_ksp_m = orbital_distance_real_to_ksp_m(semi_major_axis_real_m)
    primary_mass_ksp_kg = mass_real_to_ksp_kg(primary_mass_real_kg)
    body_mass_ksp_kg = mass_real_to_ksp_kg(body_mass_real_kg)
    return (
        2 * math.pi * math.sqrt(distance_ksp_m**3 / (G * (primary_mass_ksp_kg + body_mass_ksp_kg)))
    )
