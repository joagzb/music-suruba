import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from music.arrangements import load_genotypes
from music.musicGA import evolve_music


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Evolve music descriptors from rated songs."
    )
    parser.add_argument(
        "dataset", type=Path, help="JSON file containing rated song records"
    )
    args = parser.parse_args(argv)
    songs = load_genotypes(args.dataset)
    winner = evolve_music(songs)[0]
    print(json.dumps(winner, indent=2))


if __name__ == "__main__":
    main()
