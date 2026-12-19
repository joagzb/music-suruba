import copy
import unittest

from test_genotype import genotype

from music.steps import repair_genotype
from music.validators import validate_genotype


class DescriptorRepairTests(unittest.TestCase):
    def test_repairs_meter_subdivision_and_euclidean_grid_together(self):
        value = genotype()
        value["macro"]["time_signature"] = "3/4"
        value["rhythm"]["subdivision"] = "ternary"
        for name in ("mel_euclidean", "bass_euclidean"):
            value["rhythm"][name] = {"k": 15, "n": 16, "rot": 15}
        self.assertIs(repair_genotype(value), value)
        self.assertEqual(value["rhythm"]["subdivision"], "binary")
        for name in ("mel_euclidean", "bass_euclidean"):
            self.assertEqual(value["rhythm"][name], {"k": 11, "n": 12, "rot": 11})
        validate_genotype(value)

    def test_repair_keeps_already_valid_genotype_unchanged(self):
        value = genotype()
        before = copy.deepcopy(value)
        repair_genotype(value)
        self.assertEqual(value, before)
