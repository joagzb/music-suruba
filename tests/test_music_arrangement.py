import json
import tempfile
import unittest
from pathlib import Path

from test_genotype import seed

from music.ingest import load_songs_genotypes


class ArrangementTests(unittest.TestCase):
    def test_loads_records_in_order_without_changing_file(self):
        songs = [seed("first"), seed("second")]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "songs.json"
            path.write_text(json.dumps(songs), encoding="utf-8")
            before = path.read_bytes()
            self.assertEqual(load_songs_genotypes(path), songs)
            self.assertEqual(path.read_bytes(), before)

    def test_rejects_duplicate_ids_without_changing_file(self):
        songs = [seed("same"), seed("same")]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "songs.json"
            path.write_text(json.dumps(songs), encoding="utf-8")
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_songs_genotypes(path)
            self.assertEqual(path.read_bytes(), before)
