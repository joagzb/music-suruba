import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from test_genotype import seed

from music.ingest import load_songs_genotypes
from music.validators import validate_genotype


class MusicReorganizationContractTests(unittest.TestCase):
    def test_loader_rejects_invalid_second_record_without_writing(self):
        valid = seed("valid")
        invalid = seed("invalid")
        invalid["genotype"]["rhythm"]["mel_euclidean"]["rot"] = 16
        with self.assertRaises(ValueError):
            validate_genotype(invalid["genotype"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "songs.json"
            path.write_text(json.dumps([valid, invalid]), encoding="utf-8")
            before = hashlib.sha256(path.read_bytes()).digest()
            with self.assertRaises(ValueError):
                load_songs_genotypes(path)
            self.assertEqual(hashlib.sha256(path.read_bytes()).digest(), before)

    def test_removed_music_modules_do_not_return_as_compatibility_shims(self):
        for name in (
            "arrangement",
            "arrangements",
            "euclidean",
            "fitness.distance",
            "genotype",
            "genotype_crossover",
            "helper",
            "midi",
            "operators",
            "repair",
            "rhythm_metrics",
            "seeds",
        ):
            with self.subTest(name=name):
                self.assertIsNone(importlib.util.find_spec("music." + name))
