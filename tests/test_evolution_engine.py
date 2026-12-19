import unittest

from deap import base, creator, tools

from config.ga_config import GAConfig
from GA.ga import evolve


class EvolutionEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not hasattr(creator, "TestMaxFitness"):
            creator.create("TestMaxFitness", base.Fitness, weights=(1.0,))
            creator.create("TestIndividual", list, fitness=creator.TestMaxFitness)

    def operators(self):
        def evaluate(individual):
            return (sum(individual),)

        def mutate(individual):
            return (individual,)

        return {
            "fitness_function": evaluate,
            "crossover": tools.cxOnePoint,
            "mutation": mutate,
        }

    def test_evaluates_initial_population_without_generations(self):
        population = [creator.TestIndividual([1, 0]), creator.TestIndividual([1, 1])]
        result, history = evolve(
            population, **self.operators(), config=GAConfig(generations=0)
        )
        fitness_values = []
        for individual in result:
            fitness_values.append(individual.fitness.values)
        self.assertEqual(fitness_values, [(1.0,), (2.0,)])
        self.assertEqual(history.select("gen", "nevals"), ([0], [2]))

    def test_accepts_scalar_fitness_without_changing_tuple_callbacks(self):
        population = [creator.TestIndividual([1, 0]), creator.TestIndividual([1, 1])]
        operators = self.operators()

        def scalar_score(individual):
            return float(sum(individual))

        operators["fitness_function"] = scalar_score
        result, history = evolve(population, **operators, config=GAConfig(generations=0))
        self.assertEqual(result[0].fitness.values, (1.0,))
        self.assertEqual(result[1].fitness.values, (2.0,))
        self.assertEqual(history.select("nevals"), [2])
        self.assertFalse(population[0].fitness.valid)

    def test_scalar_nonfinite_fitness_is_rejected(self):
        population = [creator.TestIndividual([1, 0])]
        operators = self.operators()

        def scalar_score(_individual):
            return float("nan")

        operators["fitness_function"] = scalar_score
        with self.assertRaisesRegex(ValueError, "finite and nonnegative"):
            evolve(population, **operators, config=GAConfig(generations=0))

    def test_elitism_keeps_best_when_selection_chooses_worse(self):
        population = [creator.TestIndividual([0, 0]), creator.TestIndividual([1, 1])]
        result, history = evolve(
            population,
            **self.operators(),
            config=GAConfig(generations=2, elite_count=1),
        )
        self.assertEqual(len(result), 2)
        scores = []
        for individual in result:
            scores.append(individual.fitness.values[0])
        self.assertEqual(max(scores), 2.0)
        self.assertEqual(history.select("gen"), [0, 1, 2])

    def test_invalid_configuration_is_rejected(self):
        population = [creator.TestIndividual([0, 0])]
        for kwargs in (
            {"generations": -1},
            {"elite_count": 2},
            {"crossover_probability": 1.1},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                evolve(population, **self.operators(), config=GAConfig(**kwargs))

    def test_domain_mutation_is_evaluated_without_mutating_input(self):
        population = [creator.TestIndividual([0, 0])]
        operators = self.operators()

        def mutate(individual):
            individual[0] = 1
            return (individual,)

        operators["mutation"] = mutate
        result, history = evolve(
            population, **operators, config=GAConfig(mutation_probability=1.0)
        )
        self.assertEqual(list(result[0]), [1, 0])
        self.assertEqual(result[0].fitness.values, (1.0,))
        self.assertEqual(list(population[0]), [0, 0])
        self.assertFalse(population[0].fitness.valid)
        self.assertEqual(history.select("nevals"), [1, 1])


if __name__ == "__main__":
    unittest.main()
