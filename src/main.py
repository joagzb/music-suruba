import json
import sys
from collections.abc import Sequence

from music.ingest import load_songs_genotypes
from music.musicGA import evolve_music


def main(argv: Sequence[str] | None = None) -> None:
    if argv is None:
        argv = sys.argv[1:]

    (dataset,) = argv
    songs = load_songs_genotypes(dataset)
    winner = evolve_music(songs)[0]

    print(json.dumps(winner, indent=2))


if __name__ == "__main__":
    main()
