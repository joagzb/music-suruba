import copy
import random
import unittest
from unittest.mock import Mock

from test_genotype import seed

from music.transform import build_feature_vector_12d
from music.steps import apply_mutation
from music.validators import validate_genotype


class SelectField:
    def __init__(self, field):
        self.field = field

    def choice(self, values):
        if isinstance(values[0], str):
            return self.field
        return values[0]

    def randrange(self, stop):
        return stop - 1


class MusicOperatorTests(unittest.TestCase):
    def test_mutation_moves_descriptor_boundaries_inward(self):
        for field, low, high in (("brightness", 0, 1), ("dynamics", 0.2, 1)):
            for boundary in (low, high):
                with self.subTest(field=field, boundary=boundary):
                    individual = seed()
                    genes = individual["genotype"]
                    if field == "brightness":
                        genes["contour_timbre"]["timbre_profile"][field] = boundary
                    else:
                        genes["macro"]["dyn_arc"] = [boundary] * 4
                    (result,) = apply_mutation(individual, rng=SelectField(field))
                    if field == "brightness":
                        actual = genes["contour_timbre"]["timbre_profile"][field]
                    else:
                        actual = genes["macro"]["dyn_arc"][-1]
                    self.assertIs(result, individual)
                    self.assertGreaterEqual(actual, low)
                    self.assertLessEqual(actual, high)
                    self.assertNotEqual(actual, boundary)
                    validate_genotype(genes)

    def test_invalid_genotype_rejected_before_random_choice(self):
        individual = seed()
        individual["genotype"]["macro"]["mode"] = 2
        before = copy.deepcopy(individual)
        rng = Mock()
        with self.assertRaises(ValueError):
            apply_mutation(individual, rng=rng)
        self.assertEqual(individual, before)
        self.assertEqual(rng.mock_calls, [])

    def test_mutation_refreshes_features_and_preserves_validity(self):
        rng = random.Random(17)
        changed = set()
        for _ in range(120):
            individual = seed()
            before = copy.deepcopy(individual)
            (result,) = apply_mutation(individual, rng=rng)
            genes = result["genotype"]
            validate_genotype(genes)
            self.assertEqual(
                result["phenotype_metrics"]["feature_vector_12d"],
                build_feature_vector_12d(genes),
            )
            for name in ("macro", "harmony", "rhythm", "contour_timbre"):
                if genes[name] != before["genotype"][name]:
                    changed.add(name)
        self.assertEqual(changed, {"macro", "harmony", "rhythm", "contour_timbre"})
