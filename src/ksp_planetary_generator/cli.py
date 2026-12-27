"""Command-line entry point."""

import argparse
from pathlib import Path

from .export import export_mod
from .generation import generate_system


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a seeded stellar system and Kopernicus config."
    )
    parser.add_argument("--seed", type=int, default=1, help="Random seed (default: 1).")
    parser.add_argument("--planets", type=int, default=5, help="Planet count, from 1 to 8.")
    parser.add_argument(
        "--max-moons",
        type=int,
        default=2,
        help="Maximum generated moons per planet, from 0 to 4.",
    )
    parser.add_argument("--name", default="GeneratedSystem", help="System/mod name.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("GeneratedSystemMod"),
        help="Output folder (default: ./GeneratedSystemMod).",
    )
    args = parser.parse_args()

    try:
        system = generate_system(
            args.seed,
            args.planets,
            args.name,
            args.max_moons,
        )
    except ValueError as error:
        parser.error(str(error))
    config_path = export_mod(system, args.output)
    moon_count = sum(len(planet.moons) for planet in system.planets)
    print(
        f"Generated {len(system.planets)} planets and {moon_count} moons "
        f"(seed {system.seed}): {config_path}"
    )


if __name__ == "__main__":
    main()
