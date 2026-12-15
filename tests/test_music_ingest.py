import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from music.ingest import read_music_json


class MusicIngestTests(unittest.TestCase):
    def test_reads_prepared_music_properties_from_data_folder(self):
        with tempfile.TemporaryDirectory() as directory:
            data_folder = Path(directory)
            properties = {"title": "Example", "tempo": 120, "notes": [60, 64]}
            (data_folder / "song.json").write_text(
                json.dumps(properties), encoding="utf-8"
            )
            with (
                patch("music.ingest.DATA_FOLDER", data_folder),
                patch("music.ingest.REPOSITORY_ROOT", data_folder),
            ):
                result = read_music_json("song.json")
            self.assertEqual(result, properties)

    def test_rejects_paths_outside_data_folder(self):
        with tempfile.TemporaryDirectory() as directory:
            data_folder = Path(directory) / "data"
            data_folder.mkdir()
            with (
                patch("music.ingest.DATA_FOLDER", data_folder),
                patch("music.ingest.REPOSITORY_ROOT", Path(directory)),
                self.assertRaises(ValueError),
            ):
                read_music_json("../outside.json")

    def test_rejects_data_directory_resolving_outside_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repository = root / "repository"
            repository.mkdir()
            outside = root / "outside"
            outside.mkdir()
            (outside / "song.json").write_text('{"sentinel": 123}', encoding="utf-8")
            with (
                patch("music.ingest.REPOSITORY_ROOT", repository),
                patch("music.ingest.DATA_FOLDER", outside),
                self.assertRaises(ValueError),
            ):
                read_music_json("song.json")


if __name__ == "__main__":
    unittest.main()
