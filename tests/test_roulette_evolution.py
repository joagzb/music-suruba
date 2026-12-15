import inspect
import unittest
from unittest.mock import patch

import numpy as np
from deap import base

from config.ga_config import GAConfig
from GA.ga import evolve
from GA.helpers import roulette_wheel_selection


class MaxFitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, value):
        super().__init__([value])
        self.fitness = MaxFitness()


def evaluate(individual):
    return (individual[0],)


def crossover(left, right):
    return left, right


def mutation(individual):
    return (individual,)


class RouletteEvolutionTests(unittest.TestCase):
    def test_roulette_returns_index_using_normalized_numpy_probabilities(self):
        with patch("numpy.random.choice", return_value=1) as choice:
            self.assertEqual(roulette_wheel_selection([1, 3]), 1)
        self.assertEqual(choice.call_args.args, (2,))
        np.testing.assert_array_equal(choice.call_args.kwargs["p"], [0.25, 0.75])

    def test_roulette_uses_numpy_global_random_state(self):
        state = np.random.get_state()
        try:
            np.random.seed(11)
            first = roulette_wheel_selection([1, 3])
            np.random.seed(11)
            second = roulette_wheel_selection([1, 3])
            self.assertEqual(first, second)
        finally:
            np.random.set_state(state)

    def test_invalid_integer_arguments_are_rejected_at_runtime(self):
        for options in ({"generations": "1"}, {"elite_count": 0.5}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                evolve(
                    [Individual(1)],
                    fitness_function=evaluate,
                    crossover=crossover,
                    mutation=mutation,
                    config=GAConfig(**options),
                )

    def test_evolve_accepts_problem_functions_without_toolbox(self):
        self.assertNotIn("toolbox", inspect.signature(evolve).parameters)
        population = [Individual(1), Individual(2)]
        result, history = evolve(
            population,
            fitness_function=evaluate,
            crossover=crossover,
            mutation=mutation,
            config=GAConfig(
                generations=1, crossover_probability=0, mutation_probability=0
            ),
        )
        self.assertEqual(len(result), 2)
        self.assertEqual(history.select("gen"), [0, 1])
        for individual in population:
            self.assertFalse(individual.fitness.valid)

    def test_evolve_selects_by_roulette_with_positive_and_zero_scores(self):
        zero = Individual(0)
        positive = Individual(1)
        zero.fitness.values = (0,)
        positive.fitness.values = (1,)
        result, _ = evolve(
            [zero, positive],
            fitness_function=evaluate,
            crossover=crossover,
            mutation=mutation,
            config=GAConfig(crossover_probability=0, mutation_probability=0),
        )
        self.assertEqual(result, [positive, positive])

    def test_all_zero_scores_select_uniformly_without_losing_population(self):
        population = [Individual(0), Individual(0)]
        for individual in population:
            individual.fitness.values = (0,)
        population[1][0] = 1
        with patch("GA.ga.roulette_wheel_selection", side_effect=[0, 1]) as select:
            result, _ = evolve(
                population,
                fitness_function=evaluate,
                crossover=crossover,
                mutation=mutation,
                config=GAConfig(crossover_probability=0, mutation_probability=0),
            )
        self.assertEqual(len(result), 2)
        self.assertEqual(select.call_count, 2)
        self.assertEqual(select.call_args_list[0].args, ([1.0, 1.0],))
        saw_first = False
        saw_second = False
        for item in result:
            if item[0] == 0:
                saw_first = True
            if item[0] == 1:
                saw_second = True
        self.assertTrue(saw_first)
        self.assertTrue(saw_second)

    def test_wheel_rejects_negative_fitness(self):
        individual = Individual(-1)
        individual.fitness.values = (-1,)
        with self.assertRaises(ValueError):
            evolve(
                [individual],
                fitness_function=evaluate,
                crossover=crossover,
                mutation=mutation,
            )

    def test_invalid_fitness_is_rejected_at_every_evaluation_boundary(self):
        def negative_mutation(individual):
            individual[0] = -1
            return (individual,)

        cases = (
            (-1, {"generations": 0}),
            (-1, {"elite_count": 1}),
            (1, {"generations": 1, "mutation_probability": 1}),
        )
        for value, options in cases:
            with (
                self.subTest(value=value, options=options),
                self.assertRaisesRegex(
                    ValueError, "fitness values must be finite and nonnegative"
                ),
            ):
                evolve(
                    [Individual(value)],
                    fitness_function=evaluate,
                    crossover=crossover,
                    mutation=negative_mutation,
                    config=GAConfig(**options),
                )


if __name__ == "__main__":
    unittest.main()
