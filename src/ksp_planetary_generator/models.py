"""Domain models and physical consistency checks."""

import math
from dataclasses import dataclass

from scipy.constants import G

from .scale import surface_gravity_ksp_m_s2


@dataclass(frozen=True)
class Star:
    name: str
    mass_real_kg: float
    radius_real_m: float
    luminosity_solar: float
    rotation_period_real_s: float


@dataclass(frozen=True)
class Planet:
    name: str
    mass_real_kg: float
    radius_real_m: float
    semi_major_axis_real_m: float
    eccentricity: float
    inclination_deg: float
    argument_of_periapsis_deg: float
    mean_anomaly_deg: float
    rotation_period_real_s: float

    @property
    def surface_gravity_real_m_s2(self) -> float:
        return G * self.mass_real_kg / self.radius_real_m**2

    @property
    def surface_gravity_ksp_m_s2(self) -> float:
        return surface_gravity_ksp_m_s2(self.mass_real_kg, self.radius_real_m)


@dataclass(frozen=True)
class StellarSystem:
    name: str
    seed: int
    star: Star
    planets: tuple[Planet, ...]

    def validate(self) -> None:
        if not self.name or not self.planets:
            raise ValueError("A system must have a name and at least one planet.")

        if not all(
            math.isfinite(value) and value > 0
            for value in (
                self.star.mass_real_kg,
                self.star.radius_real_m,
                self.star.luminosity_solar,
                self.star.rotation_period_real_s,
            )
        ):
            raise ValueError("Star properties must be finite and positive.")

        names = {self.star.name}
        previous_outer_edge = 0.0
        for planet in self.planets:
            if planet.name in names:
                raise ValueError(f"Celestial body name is not unique: {planet.name}")
            names.add(planet.name)
            if not all(
                math.isfinite(value) and value > 0
                for value in (
                    planet.mass_real_kg,
                    planet.radius_real_m,
                    planet.semi_major_axis_real_m,
                    planet.rotation_period_real_s,
                )
            ):
                raise ValueError(f"Positive finite physical values required for {planet.name}.")
            if not 0 <= planet.eccentricity < 1:
                raise ValueError(f"Invalid eccentricity for {planet.name}.")
            if not 0 <= planet.inclination_deg <= 180:
                raise ValueError(f"Invalid inclination for {planet.name}.")
            if not all(
                math.isfinite(value)
                for value in (
                    planet.inclination_deg,
                    planet.argument_of_periapsis_deg,
                    planet.mean_anomaly_deg,
                )
            ):
                raise ValueError(f"Orbital angles must be finite for {planet.name}.")
            periapsis = planet.semi_major_axis_real_m * (1 - planet.eccentricity)
            apoapsis = planet.semi_major_axis_real_m * (1 + planet.eccentricity)
            if periapsis <= previous_outer_edge:
                raise ValueError(f"Adjacent generated orbits cross at {planet.name}.")
            previous_outer_edge = apoapsis

        if len(names) != len(self.planets) + 1:
            raise ValueError("Celestial body names must be unique.")
