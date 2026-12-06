import math
import random
import unittest

from deap import base

from evo_music.evolution.selection import sigma_scale, stochastic_universal_sample


class MaxFitness(base.Fitness):
    weights = (1.0,)


class Individual:
    def __init__(self, value):
        self.fitness = MaxFitness((value,))


class SelectionTests(unittest.TestCase):
    def test_equal_decimal_scores_scale_to_exact_ones(self) -> None:
        self.assertEqual(sigma_scale([0.2] * 3), [1.0] * 3)
        self.assertEqual(sigma_scale([-0.1] * 3), [1.0] * 3)

    def test_adjacent_unequal_scores_preserve_weights_and_seeded_picks(self) -> None:
        scores = [0.1, math.nextafter(0.1, 1.0)]
        self.assertEqual(sigma_scale(scores), [1.0, 1.7071067811865475])
        population = [Individual(score) for score in scores]
        self.assertEqual(stochastic_universal_sample(population, 2, rng=random.Random(19)), population)

    def test_adjacent_scores_at_upper_boundary_keep_positive_selection_weight(self) -> None:
        scores = [math.nextafter(1.0, 0.0), 1.0]
        self.assertEqual(sigma_scale(scores), [0.29289321881345254, 1.0])
        population = [Individual(score) for score in scores]
        self.assertEqual(
            stochastic_universal_sample(population, 8, rng=random.Random(19)),
            [population[0]] * 2 + [population[1]] * 6,
        )

    def test_equal_fitness_scales_uniformly(self):
        self.assertEqual(sigma_scale([4.0, 4.0, 4.0]), [1.0, 1.0, 1.0])
        self.assertEqual(sigma_scale([0.1, 0.1, 0.1]), [1.0, 1.0, 1.0])

    def test_scales_by_population_standard_deviation_and_clamps(self):
        values = sigma_scale([0.0, 0.0, 0.0, 0.0, 10.0])
        self.assertAlmostEqual(values[0], 0.75)
        self.assertAlmostEqual(values[-1], 2.0)
        self.assertEqual(sigma_scale([-100, 1, 1, 1, 1, 1])[0], 0.0)
        self.assertNotEqual(sigma_scale([0.1, 0.1 + 1e-16]), [1.0, 1.0])

    def test_sus_samples_thirty_and_preserves_uniform_population(self):
        population = [Individual(4.0) for _ in range(30)]
        selected = stochastic_universal_sample(population, 30, rng=random.Random(3))
        self.assertEqual(selected, population)

    def test_sus_retains_high_expected_count_and_handles_zero_count(self):
        population = [Individual(0) for _ in range(4)] + [Individual(10)]
        selected = stochastic_universal_sample(population, 5, rng=random.Random(1))
        self.assertGreaterEqual(selected.count(population[-1]), 2)
        self.assertEqual(stochastic_universal_sample(population, 0), [])

    def test_invalid_fitness_and_counts_are_rejected(self):
        with self.assertRaises(ValueError):
            sigma_scale([float("nan")])
        with self.assertRaises(ValueError):
            stochastic_universal_sample([], 1)
        with self.assertRaises(ValueError):
            stochastic_universal_sample([Individual(1)], -1)


if __name__ == "__main__":
    unittest.main()
