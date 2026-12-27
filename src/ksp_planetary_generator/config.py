"""Kopernicus ConfigNode construction and serialization."""

from dataclasses import dataclass, field

from .models import Moon, Planet, StellarSystem
from .scale import (
    mass_real_to_ksp_kg,
    orbital_distance_real_to_ksp_m,
    radius_real_to_ksp_m,
    time_real_to_ksp_s,
)
from .transitions import moon_transition_distances_for_radius, transition_distances_for_radius

TRACKING_MAX_ZOOM_RADIUS_FACTOR = 1.3


@dataclass
class ConfigNode:
    name: str
    values: list[tuple[str, str]] = field(default_factory=list)
    children: list["ConfigNode"] = field(default_factory=list)

    def render(self, depth: int = 0) -> str:
        indent = "    " * depth
        lines = [f"{indent}{self.name}", f"{indent}{{"]
        lines.extend(f"{'    ' * (depth + 1)}{key} = {value}" for key, value in self.values)
        for child in self.children:
            lines.append(child.render(depth + 1))
        lines.append(f"{indent}}}")
        return "\n".join(lines)


def _number(value: float) -> str:
    return f"{value:.12g}"


def _moon_node(moon: Moon, parent_name: str, system_name: str) -> ConfigNode:
    radius_ksp_m = radius_real_to_ksp_m(moon.radius_real_m)
    transitions = moon_transition_distances_for_radius(radius_ksp_m)
    return ConfigNode(
        "Body",
        values=[("name", moon.name), ("cacheFile", f"{system_name}/Cache/{moon.name}.bin")],
        children=[
            ConfigNode("Template", values=[("name", "Mun")]),
            ConfigNode(
                "Properties",
                values=[
                    ("description", f"A procedurally generated moon orbiting {parent_name}."),
                    ("radius", _number(radius_ksp_m)),
                    ("maxZoom", _number(radius_ksp_m * TRACKING_MAX_ZOOM_RADIUS_FACTOR)),
                    ("mass", _number(mass_real_to_ksp_kg(moon.mass_real_kg))),
                    ("rotationPeriod", _number(time_real_to_ksp_s(moon.rotation_period_real_s))),
                    ("tidallyLocked", "true" if moon.tidally_locked else "false"),
                    ("initialRotation", "0"),
                    ("isHomeWorld", "false"),
                ],
            ),
            ConfigNode(
                "ScaledVersion",
                values=[
                    ("fadeStart", _number(transitions.scaled_fade_start_ksp_m)),
                    ("fadeEnd", _number(transitions.scaled_fade_end_ksp_m)),
                ],
            ),
            ConfigNode(
                "Orbit",
                values=[
                    ("referenceBody", parent_name),
                    (
                        "semiMajorAxis",
                        _number(orbital_distance_real_to_ksp_m(moon.semi_major_axis_real_m)),
                    ),
                    ("eccentricity", _number(moon.eccentricity)),
                    ("inclination", _number(moon.inclination_deg)),
                    ("argumentOfPeriapsis", _number(moon.argument_of_periapsis_deg)),
                    ("meanAnomalyAtEpochD", _number(moon.mean_anomaly_deg)),
                    ("epoch", "0"),
                    ("color", "0.62, 0.63, 0.71, 1"),
                ],
            ),
            ConfigNode(
                "PQS",
                values=[
                    ("fadeStart", _number(transitions.pqs_fade_start_ksp_m)),
                    ("fadeEnd", _number(transitions.pqs_fade_end_ksp_m)),
                    ("deactivateAltitude", _number(transitions.pqs_deactivate_altitude_ksp_m)),
                ],
            ),
        ],
    )


def _planet_node(planet: Planet, system_name: str) -> ConfigNode:
    radius_ksp_m = radius_real_to_ksp_m(planet.radius_real_m)
    transitions = transition_distances_for_radius(radius_ksp_m)
    return ConfigNode(
        "Body",
        values=[("name", planet.name), ("cacheFile", f"{system_name}/Cache/{planet.name}.bin")],
        children=[
            ConfigNode("Template", values=[("name", "Duna")]),
            ConfigNode(
                "Properties",
                values=[
                    ("description", f"A procedurally generated world in {planet.name}."),
                    ("radius", _number(radius_ksp_m)),
                    ("maxZoom", _number(radius_ksp_m * TRACKING_MAX_ZOOM_RADIUS_FACTOR)),
                    ("mass", _number(mass_real_to_ksp_kg(planet.mass_real_kg))),
                    (
                        "rotationPeriod",
                        _number(time_real_to_ksp_s(planet.rotation_period_real_s)),
                    ),
                    ("tidallyLocked", "false"),
                    ("initialRotation", "0"),
                    ("isHomeWorld", "false"),
                ],
            ),
            ConfigNode(
                "ScaledVersion",
                values=[
                    ("fadeStart", _number(transitions.scaled_fade_start_ksp_m)),
                    ("fadeEnd", _number(transitions.scaled_fade_end_ksp_m)),
                ],
            ),
            ConfigNode(
                "Orbit",
                values=[
                    ("referenceBody", "Sun"),
                    (
                        "semiMajorAxis",
                        _number(orbital_distance_real_to_ksp_m(planet.semi_major_axis_real_m)),
                    ),
                    ("eccentricity", _number(planet.eccentricity)),
                    ("inclination", _number(planet.inclination_deg)),
                    ("argumentOfPeriapsis", _number(planet.argument_of_periapsis_deg)),
                    ("meanAnomalyAtEpochD", _number(planet.mean_anomaly_deg)),
                    ("epoch", "0"),
                    ("color", "0.55, 0.68, 0.82, 1"),
                ],
            ),
            ConfigNode(
                "PQS",
                values=[
                    ("fadeStart", _number(transitions.pqs_fade_start_ksp_m)),
                    ("fadeEnd", _number(transitions.pqs_fade_end_ksp_m)),
                    ("deactivateAltitude", _number(transitions.pqs_deactivate_altitude_ksp_m)),
                ],
            ),
        ],
    )


def render_kopernicus_config(system: StellarSystem) -> str:
    """Render a ModuleManager patch that adjusts Kerbol and adds generated planets."""
    system.validate()
    root = ConfigNode(
        f"@Kopernicus:FOR[{system.name}]",
        children=[
            ConfigNode(
                "@Body[Sun]",
                children=[
                    ConfigNode(
                        "@Properties",
                        values=[
                            ("radius", _number(radius_real_to_ksp_m(system.star.radius_real_m))),
                            ("mass", _number(mass_real_to_ksp_kg(system.star.mass_real_kg))),
                            (
                                "rotationPeriod",
                                _number(time_real_to_ksp_s(system.star.rotation_period_real_s)),
                            ),
                        ],
                    ),
                    ConfigNode(
                        "@ScaledVersion",
                        children=[
                            ConfigNode(
                                "Light",
                                values=[
                                    ("luminosity", _number(system.star.luminosity_solar)),
                                    ("givesOffLight", "true"),
                                ],
                            )
                        ],
                    ),
                ],
            ),
            *(
                body
                for planet in system.planets
                for body in (
                    _planet_node(planet, system.name),
                    *(_moon_node(moon, planet.name, system.name) for moon in planet.moons),
                )
            ),
        ],
    )
    return (
        "// Generated by KSP-Planetary-Generator; edits will be overwritten.\n"
        + root.render()
        + "\n"
    )
