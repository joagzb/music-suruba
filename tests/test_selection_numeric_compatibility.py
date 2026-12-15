import unittest
from fractions import Fraction

import numpy as np
from deap import base

from config.ga_config import GAConfig
from GA.ga import evolve


class RationalFitness(base.Fitness):
    weights = (1,)


class RealFitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, value, fitness_class):
        super().__init__([value])
        self.fitness = fitness_class()


def evaluate(individual):
    return (individual[0],)


def crossover(left, right):
    return left, right


def mutate(individual):
    return (individual,)


class SelectionNumericCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(np.random.set_state, np.random.get_state())
        np.random.seed(42)

    def assert_scores_can_select(self, items):
        final, history = evolve(
            items,
            fitness_function=evaluate,
            crossover=crossover,
            mutation=mutate,
            config=GAConfig(crossover_probability=0, mutation_probability=0),
        )
        self.assertEqual(len(final), 2)
        self.assertEqual(history.select("nevals"), [2, 0])
        for item, expected in zip(final, (items[1], items[1]), strict=True):
            self.assertEqual(item, expected)
            self.assertIsNot(item, expected)
        for item in items:
            self.assertFalse(item.fitness.valid)

    def test_exact_rational_scores(self):
        items = [
            Individual(Fraction(1, 3), RationalFitness),
            Individual(Fraction(2, 3), RationalFitness),
        ]
        self.assert_scores_can_select(items)

    def test_half_precision_scores_with_finite_total(self):
        items = [
            Individual(np.float16(40000), RealFitness),
            Individual(np.float16(40000), RealFitness),
        ]
        self.assert_scores_can_select(items)


if __name__ == "__main__":
    unittest.main()
