"""Read prepared music data from the repository's data directory."""

import json
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DATA_FOLDER = REPOSITORY_ROOT / "data"


def read_music_json(filename: str) -> Any:
    """Read a JSON file inside data without assuming its music schema."""
    data_folder = DATA_FOLDER.resolve()
    if not data_folder.is_relative_to(REPOSITORY_ROOT.resolve()):
        raise ValueError("music JSON must be inside the data folder")
    path = (data_folder / filename).resolve()
    if not path.is_relative_to(data_folder):
        raise ValueError("music JSON must be inside the data folder")
    with path.open(encoding="utf-8") as source:
        return json.load(source)
