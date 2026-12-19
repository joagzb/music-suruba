import json
from pathlib import Path

from DataContraints import MIN_RATED_SONGS
from music.types import MusicData
from music.validators import validate_rated_song_records


def load_songs_genotypes(path: str | Path) -> list[MusicData]:
    """Read and validate the generation-zero records used by the descriptor CLI."""
    with Path(path).open(encoding="utf-8") as source:
        songs = json.load(source)

    if not isinstance(songs, list) or len(songs) < MIN_RATED_SONGS:
        raise ValueError("Expected at least two rated song records")

    validate_rated_song_records(songs)
    return songs
