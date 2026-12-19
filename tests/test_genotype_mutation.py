import copy
import random
import unittest

from test_genotype import genotype

from music.steps import mutate_genotype
from music.validators import validate_genotype


class GenotypeMutationTests(unittest.TestCase):
    def test_mutation_varies_multiple_properties_within_bounds(self):
        rng = random.Random(17)
        changed = set()
        for _ in range(120):
            individual = genotype()
            before = copy.deepcopy(individual)
            (result,) = mutate_genotype(individual, rng=rng)
            self.assertIs(result, individual)
            validate_genotype(result)
            if result["macro"]["bpm_q"] != before["macro"]["bpm_q"]:
                changed.add("tempo")
            if result["macro"]["dyn_arc"] != before["macro"]["dyn_arc"]:
                changed.add("dynamics")
            if (
                result["contour_timbre"]["timbre_profile"]
                != before["contour_timbre"]["timbre_profile"]
            ):
                changed.add("timbre")
        self.assertEqual(changed, {"tempo", "dynamics", "timbre"})

    def test_invalid_input_is_rejected_without_changes(self):
        individual = genotype()
        individual["rhythm"]["mel_euclidean"]["rot"] = 16
        before = copy.deepcopy(individual)
        with self.assertRaises(ValueError):
            mutate_genotype(individual, rng=random.Random(1))
        self.assertEqual(individual, before)
