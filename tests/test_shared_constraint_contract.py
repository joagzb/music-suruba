import unittest
from pathlib import Path

from test_genotype import genotype

import DataContraints
from music.validators import validate_genotype


class SharedConstraintContractTests(unittest.TestCase):
    def test_exact_filename_and_continuous_bias(self):
        self.assertEqual(Path(DataContraints.__file__).name, "DataContraints.py")
        value = genotype()
        value["contour_timbre"]["chord_tone_bias"] = 0.537
        validate_genotype(value)
        value["contour_timbre"]["chord_tone_bias"] = 0.49
        with self.assertRaises(ValueError):
            validate_genotype(value)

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
