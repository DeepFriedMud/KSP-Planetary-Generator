from dataclasses import replace

import pytest

from ksp_planetary_generator.generation import generate_system


def test_generation_is_reproducible():
    assert generate_system(1234) == generate_system(1234)


def test_planets_have_non_crossing_orbits():
    system = generate_system(5, planet_count=8)
    system.validate()
    for inner, outer in zip(system.planets, system.planets[1:]):
        assert inner.semi_major_axis_real_m * (1 + inner.eccentricity) < (
            outer.semi_major_axis_real_m * (1 - outer.eccentricity)
        )


def test_validation_rejects_crossing_orbits():
    system = generate_system(8, planet_count=2)
    crossing_planet = replace(
        system.planets[1],
        semi_major_axis_real_m=system.planets[0].semi_major_axis_real_m,
    )
    invalid_system = replace(system, planets=(system.planets[0], crossing_planet))

    with pytest.raises(ValueError, match="orbits cross"):
        invalid_system.validate()


@pytest.mark.parametrize("count", [0, 9])
def test_planet_count_out_of_range_is_rejected(count):
    with pytest.raises(ValueError, match="planet_count"):
        generate_system(1, planet_count=count)


def test_invalid_system_name_is_rejected():
    with pytest.raises(ValueError, match="system_name"):
        generate_system(1, system_name="new-system")
