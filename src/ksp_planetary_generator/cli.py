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
    parser.add_argument("--name", default="GeneratedSystem", help="System/mod name.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("GeneratedSystemMod"),
        help="Output folder (default: ./GeneratedSystemMod).",
    )
    args = parser.parse_args()

    try:
        system = generate_system(args.seed, args.planets, args.name)
    except ValueError as error:
        parser.error(str(error))
    config_path = export_mod(system, args.output)
    print(f"Generated {len(system.planets)} planets (seed {system.seed}): {config_path}")


if __name__ == "__main__":
    main()
