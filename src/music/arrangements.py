import json
from pathlib import Path

from music.helper import validate_record
from music.types import MusicData


def load_genotypes(path: str | Path) -> list[MusicData]:
    with Path(path).open(encoding="utf-8") as source:
        values = json.load(source)
    if not isinstance(values, list) or len(values) < 2:
        raise ValueError("Expected at least two rated song records")
    for value in values:
        validate_record(value, seed=True)
    identifiers = set()
    for value in values:
        identifiers.add(value["individual_id"])
    if len(identifiers) != len(values):
        raise ValueError("Duplicate individual IDs")
    return values
