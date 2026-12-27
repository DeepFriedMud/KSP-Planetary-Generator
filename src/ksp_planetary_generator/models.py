"""Domain models and physical consistency checks."""

import math
from dataclasses import dataclass, field

from scipy.constants import G

from .physics import bulk_density_kg_m3, fluid_roche_limit_m, hill_sphere_radius_m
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
    moons: tuple["Moon", ...] = field(default_factory=tuple)

    @property
    def surface_gravity_real_m_s2(self) -> float:
        return G * self.mass_real_kg / self.radius_real_m**2

    @property
    def surface_gravity_ksp_m_s2(self) -> float:
        return surface_gravity_ksp_m_s2(self.mass_real_kg, self.radius_real_m)


@dataclass(frozen=True)
class Moon:
    name: str
    mass_real_kg: float
    radius_real_m: float
    semi_major_axis_real_m: float
    eccentricity: float
    inclination_deg: float
    argument_of_periapsis_deg: float
    mean_anomaly_deg: float
    rotation_period_real_s: float
    tidally_locked: bool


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

            hill_radius = hill_sphere_radius_m(
                planet.semi_major_axis_real_m,
                planet.eccentricity,
                planet.mass_real_kg,
                self.star.mass_real_kg,
            )
            planet_density = bulk_density_kg_m3(
                planet.mass_real_kg,
                planet.radius_real_m,
            )
            previous_moon_outer_edge = planet.radius_real_m
            for moon in planet.moons:
                if moon.name in names:
                    raise ValueError(f"Celestial body name is not unique: {moon.name}")
                names.add(moon.name)
                if not all(
                    math.isfinite(value) and value > 0
                    for value in (
                        moon.mass_real_kg,
                        moon.radius_real_m,
                        moon.semi_major_axis_real_m,
                        moon.rotation_period_real_s,
                    )
                ):
                    raise ValueError(f"Positive finite physical values required for {moon.name}.")
                if not 0 <= moon.eccentricity < 1:
                    raise ValueError(f"Invalid eccentricity for {moon.name}.")
                moon_density = bulk_density_kg_m3(
                    moon.mass_real_kg,
                    moon.radius_real_m,
                )
                roche_limit = fluid_roche_limit_m(
                    planet.radius_real_m,
                    planet_density,
                    moon_density,
                )
                moon_periapsis = moon.semi_major_axis_real_m * (1 - moon.eccentricity)
                moon_apoapsis = moon.semi_major_axis_real_m * (1 + moon.eccentricity)
                if moon_periapsis <= max(planet.radius_real_m * 1.02, roche_limit * 1.05):
                    raise ValueError(f"{moon.name} is inside the surface or Roche limit.")
                if moon_periapsis <= previous_moon_outer_edge:
                    raise ValueError(f"Adjacent moon orbits cross at {moon.name}.")
                if moon_apoapsis >= hill_radius * 0.5:
                    raise ValueError(
                        f"{moon.name} extends outside the planet's stable Hill region."
                    )
                previous_moon_outer_edge = moon_apoapsis

        moon_count = sum(len(planet.moons) for planet in self.planets)
        if len(names) != len(self.planets) + moon_count + 1:
            raise ValueError("Celestial body names must be unique.")
