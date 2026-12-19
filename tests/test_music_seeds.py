import json
import tempfile
import unittest
from pathlib import Path

from test_genotype import seed

from music.ingest import load_songs_genotypes


class SeedTests(unittest.TestCase):
    def load(self, value):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "songs.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            return load_songs_genotypes(path)

    def test_loads_valid_rated_records(self):
        songs = [seed("first"), seed("second")]
        self.assertEqual(self.load(songs), songs)

    def test_rejects_stale_feature_vectors(self):
        first, second = seed("first"), seed("second")
        second["phenotype_metrics"]["feature_vector_12d"][0] = 0.1234
        with self.assertRaisesRegex(ValueError, "Stale feature vector"):
            self.load([first, second])

    def test_rejects_invalid_seed_metadata(self):
        for field, value in (("generation", 1), ("parent_ids", ["parent"])):
            first, second = seed("first"), seed("second")
            second[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.load([first, second])

    def test_rejects_invalid_or_duplicate_records(self):
        with self.assertRaisesRegex(ValueError, "at least two"):
            self.load([seed()])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.load([seed(), seed()])
        first, second = seed("first"), seed("second")
        second["user_rating"] = 0
        with self.assertRaises(ValueError):
            self.load([first, second])


if __name__ == "__main__":
    unittest.main()
