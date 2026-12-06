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
    def test_equal_fitness_scales_uniformly(self):
        self.assertEqual(sigma_scale([4.0, 4.0, 4.0]), [1.0, 1.0, 1.0])

    def test_scales_by_population_standard_deviation_and_clamps(self):
        values = sigma_scale([0.0, 0.0, 0.0, 0.0, 10.0])
        self.assertAlmostEqual(values[0], 0.75)
        self.assertAlmostEqual(values[-1], 2.0)
        self.assertEqual(sigma_scale([-100, 1, 1, 1, 1, 1])[0], 0.0)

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
