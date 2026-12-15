import unittest
from pathlib import Path

import DataContraints
from music.helper import validate_genotype


class SharedConstraintContractTests(unittest.TestCase):
    def test_exact_filename_continuous_bias_and_no_fixed_variance_cap(self):
        self.assertEqual(Path(DataContraints.__file__).name, "DataContraints.py")
        genotype = {
            "block_a": {
                "pitch_class": 0,
                "mode": 1,
                "bpm_q": 65,
                "form_pattern": "AABA",
                "register_band": "M",
                "dyn_arc": [80],
            },
            "block_b": {
                "bars": [{"degree": "I", "quality": "M", "ext": "none"}],
                "cadence_type": "authentic_V_I_or_V_i",
            },
            "block_c": {
                "n_grid": 8,
                "k_mel": 2,
                "k_bass": 7,
                "rot_mel": 0,
                "rot_bass": 7,
            },
            "block_d": {
                "contour_vector": [[0]],
                "interval_var_target": 250,
                "chord_tone_bias": 0.537,
                "timbre_patch": 0,
            },
        }
        validate_genotype(genotype)
        genotype["block_d"]["interval_var_target"] = -0.01
        with self.assertRaisesRegex(
            ValueError, "^interval_var_target must be nonnegative$"
        ):
            validate_genotype(genotype)

    def test_remaining_explicit_ranges_are_shared(self):
        expected = {
            "MIN_ROTATION": 0,
            "INTERACTIVE_GENERATIONS_MIN": 3,
            "INTERACTIVE_GENERATIONS_MAX": 5,
            "INTERACTIVE_QUERY_CANDIDATES_MIN": 5,
            "INTERACTIVE_QUERY_CANDIDATES_MAX": 6,
        }
        for name, value in expected.items():
            with self.subTest(name=name):
                self.assertEqual(getattr(DataContraints, name, None), value)
