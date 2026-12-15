import unittest
from unittest.mock import patch

from deap import base, tools

from config.ga_config import GAConfig
from GA.ga import evolve


class Fitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, value):
        super().__init__([value])
        self.fitness = Fitness()


def evaluate(individual):
    return (individual[0],)


def crossover(left, right):
    return left, right


def mutation(individual):
    return (individual,)


class EliteLifetimeTests(unittest.TestCase):
    def test_elites_are_ranked_once(self):
        population = [Individual(0), Individual(1), Individual(2)]
        config = GAConfig(
            generations=1,
            crossover_probability=0,
            mutation_probability=0,
            elite_count=2,
        )
        with patch.object(tools, "selBest", wraps=tools.selBest) as select:
            final, _ = evolve(
                population,
                fitness_function=evaluate,
                crossover=crossover,
                mutation=mutation,
                config=config,
            )
        self.assertEqual(final[:2], [[2], [1]])
        self.assertEqual(select.call_count, 1)

    def test_elite_protection_stops_after_configured_generations(self):
        population = [Individual(10), Individual(1)]
        config = GAConfig(
            generations=4,
            crossover_probability=0,
            mutation_probability=0,
            elite_count=1,
        )
        with patch("GA.ga.roulette_wheel_selection", return_value=1):
            final, history = evolve(
                population,
                fitness_function=evaluate,
                crossover=crossover,
                mutation=mutation,
                config=config,
            )
        self.assertEqual(final, [[1], [1]])
        self.assertEqual(history.select("gen"), [0, 1, 2, 3, 4])
        self.assertFalse(population[0].fitness.valid)

    def test_offspring_is_eligible_for_elitism_again(self):
        def increment(individual):
            individual[0] += 1
            return (individual,)

        config = GAConfig(
            generations=3,
            elite_count=1,
            max_elite_generations=1,
            mutation_probability=1,
        )
        final, history = evolve(
            [Individual(5)],
            fitness_function=evaluate,
            crossover=crossover,
            mutation=increment,
            config=config,
        )
        self.assertEqual(final, [[6]])
        self.assertEqual(history.select("nevals"), [1, 0, 1, 0])

    def test_rejects_invalid_elite_limit(self):
        for value in (0, -1, 1.5, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                GAConfig(max_elite_generations=value)

    def test_expired_elites_can_be_parents_and_duplicate_offspring_are_independent(
        self,
    ):
        calls = []

        def mutate(individual):
            calls.append(individual[0])
            individual[0] = 0
            return (individual,)

        population = [Individual(0), Individual(10)]
        config = GAConfig(
            generations=7,
            crossover_probability=0,
            mutation_probability=1,
            elite_count=2,
        )
        final, history = evolve(
            population,
            fitness_function=evaluate,
            crossover=crossover,
            mutation=mutate,
            config=config,
        )
        self.assertEqual(history.select("nevals"), [2, 0, 0, 0, 2, 0, 0, 0])
        self.assertEqual(calls, [10, 10])
        self.assertIsNot(final[0], final[1])
        self.assertIsNot(final[0].fitness, final[1].fitness)
        self.assertFalse(population[1].fitness.valid)


if __name__ == "__main__":
    unittest.main()
