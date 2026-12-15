import copy
import json
import tempfile
import unittest
from pathlib import Path

from music.arrangements import load_genotypes
from music.helper import validate_genotype


def genotype():
    return {
        "block_a": {
            "pitch_class": 0,
            "mode": 1,
            "bpm_q": 110,
            "form_pattern": "AABA",
            "register_band": "M",
            "dyn_arc": [64, 80, 72],
        },
        "block_b": {
            "bars": [
                {"degree": "I", "quality": "M", "ext": "none"},
                {"degree": "V", "quality": "M", "ext": "7"},
            ],
            "cadence_type": "authentic_V_I_or_V_i",
        },
        "block_c": {"k_mel": 3, "k_bass": 2, "n_grid": 8, "rot_mel": 0, "rot_bass": 1},
        "block_d": {
            "contour_vector": [[-2, -1, 0, 1, 2]],
            "interval_var_target": 4,
            "chord_tone_bias": 0.7,
            "timbre_patch": 0,
        },
    }


class GenotypeTests(unittest.TestCase):
    def test_accepts_four_blocks_without_mutating_input(self):
        value = genotype()
        before = copy.deepcopy(value)
        self.assertIsNone(validate_genotype(value))
        self.assertEqual(value, before)

    def test_loads_valid_json_array(self):
        value = [genotype()]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "genotypes.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            self.assertEqual(load_genotypes(path), value)

    def test_rejects_invalid_macro_values(self):
        for field, invalid in (
            ("pitch_class", 12),
            ("mode", 2),
            ("bpm_q", 64),
            ("form_pattern", "AAA"),
            ("register_band", "X"),
        ):
            value = genotype()
            value["block_a"][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_genotype(value)

    def test_rejects_invalid_harmony_rhythm_and_contour(self):
        for block, field, invalid in (
            ("block_b", "cadence_type", "none"),
            ("block_c", "n_grid", 10),
            ("block_c", "k_mel", 8),
            ("block_c", "rot_bass", 8),
            ("block_d", "contour_vector", [[3]]),
            ("block_d", "chord_tone_bias", 0.91),
        ):
            value = genotype()
            value[block][field] = invalid
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_genotype(value)

    def test_rejects_invalid_chord_and_accepts_bounded_bias(self):
        value = genotype()
        value["block_b"]["bars"][0]["degree"] = "VIII"
        with self.assertRaises(ValueError):
            validate_genotype(value)
        value = genotype()
        value["block_d"]["chord_tone_bias"] = 0.705
        self.assertIsNone(validate_genotype(value))


if __name__ == "__main__":
    unittest.main()
