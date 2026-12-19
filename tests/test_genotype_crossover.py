import copy
import unittest
from unittest.mock import Mock

from test_genotype import seed

from music.transform import build_feature_vector_12d, refresh_features
from music.steps import crossover
from music.validators import validate_genotype


class GenotypeCrossoverTests(unittest.TestCase):
    def test_swaps_only_selected_whole_block_and_refreshes_features(self):
        left, right = seed("left"), seed("right")
        right["genotype"]["harmony"]["harmonic_complexity"] = 0.2
        refresh_features(right)
        before_left, before_right = copy.deepcopy(left), copy.deepcopy(right)
        rng = Mock()
        rng.randint.return_value = 1
        rng.sample.return_value = ["harmony"]
        child, sibling = crossover(left, right, rng=rng)
        self.assertIs(child, left)
        self.assertIs(sibling, right)
        self.assertEqual(
            child["genotype"]["harmony"], before_right["genotype"]["harmony"]
        )
        self.assertEqual(
            sibling["genotype"]["harmony"], before_left["genotype"]["harmony"]
        )
        for name in ("macro", "rhythm", "contour_timbre"):
            self.assertEqual(child["genotype"][name], before_left["genotype"][name])
            self.assertEqual(sibling["genotype"][name], before_right["genotype"][name])
        for record in (child, sibling):
            self.assertEqual(
                record["phenotype_metrics"]["feature_vector_12d"],
                build_feature_vector_12d(record["genotype"]),
            )

    def test_macro_swap_repairs_coupled_grids(self):
        left, right = seed("left"), seed("right")
        right["genotype"]["macro"]["time_signature"] = "3/4"
        rhythm = right["genotype"]["rhythm"]
        for name in ("mel_euclidean", "bass_euclidean"):
            rhythm[name] = {"k": 3, "n": 12, "rot": 2}
        refresh_features(right)
        rng = Mock()
        rng.randint.return_value = 1
        rng.sample.return_value = ["macro"]
        crossover(left, right, rng=rng)
        for record, grid in ((left, 12), (right, 16)):
            validate_genotype(record["genotype"])
            for name in ("mel_euclidean", "bass_euclidean"):
                pulse = record["genotype"]["rhythm"][name]
                self.assertEqual(pulse["n"], grid)
                self.assertLess(pulse["rot"], grid)

    def test_invalid_parent_is_rejected_before_randomness_or_mutation(self):
        left, right = seed("left"), seed("right")
        right["genotype"]["rhythm"]["mel_euclidean"]["rot"] = 16
        before = copy.deepcopy((left, right))
        rng = Mock()
        with self.assertRaises(ValueError):
            crossover(left, right, rng=rng)
        self.assertEqual((left, right), before)
        self.assertEqual(rng.mock_calls, [])
