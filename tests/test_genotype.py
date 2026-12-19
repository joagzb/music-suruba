import copy
import json
import tempfile
import unittest
from pathlib import Path

from music.ingest import load_songs_genotypes
from music.transform import refresh_features
from music.validators import validate_genotype


def seed(identifier="seed_0"):
    example = Path(__file__).resolve().parents[1] / "data" / "example.json"
    record = json.loads(example.read_text(encoding="utf-8"))
    record["individual_id"] = identifier
    refresh_features(record)
    return record


def genotype():
    return seed()["genotype"]


class GenotypeTests(unittest.TestCase):
    def test_accepts_four_blocks_without_mutating_input(self):
        value = genotype()
        before = copy.deepcopy(value)
        self.assertIsNone(validate_genotype(value))
        self.assertEqual(value, before)

    def test_loads_valid_json_array(self):
        value = [seed("first"), seed("second")]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "songs.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            self.assertEqual(load_songs_genotypes(path), value)

    def test_rejects_invalid_macro_values(self):
        for field, invalid in (
            ("pitch_class", 12),
            ("mode", 2),
            ("bpm_q", 64),
            ("form_pattern", "AAA"),
            ("register_band", "X"),
        ):
            value = genotype()
            value["macro"][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_genotype(value)

    def test_rejects_invalid_harmony_rhythm_and_contour(self):
        changes = (
            ("harmony", "harmonic_complexity", 1.1),
            ("rhythm", "syncopation_target", -0.1),
            ("contour_timbre", "note_density", 1.1),
            ("contour_timbre", "chord_tone_bias", 0.91),
        )
        for block, field, invalid in changes:
            value = genotype()
            value[block][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_genotype(value)
        for field, invalid in (("n", 10), ("k", 16), ("rot", 16)):
            value = genotype()
            value["rhythm"]["mel_euclidean"][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_genotype(value)

    def test_bias_accepts_continuous_values_within_bounds(self):
        value = genotype()
        value["contour_timbre"]["chord_tone_bias"] = 0.705
        self.assertIsNone(validate_genotype(value))
        value["contour_timbre"]["chord_tone_bias"] = 0.91
        with self.assertRaises(ValueError):
            validate_genotype(value)


if __name__ == "__main__":
    unittest.main()
