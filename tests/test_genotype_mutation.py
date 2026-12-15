import copy
import random
import unittest

from test_genotype import genotype

from music.helper import validate_genotype
from music.steps import mutate_genotype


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
            self.assertEqual(result["block_b"], before["block_b"])
            self.assertEqual(result["block_c"], before["block_c"])
            if result["block_a"]["bpm_q"] != before["block_a"]["bpm_q"]:
                changed.add("tempo")
            if result["block_a"]["dyn_arc"] != before["block_a"]["dyn_arc"]:
                changed.add("dynamics")
            if result["block_d"]["timbre_patch"] != before["block_d"]["timbre_patch"]:
                changed.add("timbre")
        self.assertEqual(changed, {"tempo", "dynamics", "timbre"})

    def test_invalid_input_is_rejected_without_changes(self):
        individual = genotype()
        individual["block_c"]["rot_mel"] = 8
        before = copy.deepcopy(individual)
        with self.assertRaises(ValueError):
            mutate_genotype(individual, rng=random.Random(1))
        self.assertEqual(individual, before)
