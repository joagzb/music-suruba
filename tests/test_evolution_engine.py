import unittest

from deap import base, creator, tools

from evo_music.evolution.engine import evolve


class EvolutionEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not hasattr(creator, "TestMaxFitness"):
            creator.create("TestMaxFitness", base.Fitness, weights=(1.0,))
            creator.create("TestIndividual", list, fitness=creator.TestMaxFitness)

    def make_toolbox(self):
        toolbox = base.Toolbox()
        toolbox.register("evaluate", lambda individual: (sum(individual),))
        toolbox.register("select", lambda population, k: [population[0]] * k)
        toolbox.register("mate", tools.cxOnePoint)
        toolbox.register("mutate", lambda individual: (individual,))
        return toolbox

    def test_evaluates_initial_population_without_generations(self):
        population = [creator.TestIndividual([1, 0]), creator.TestIndividual([1, 1])]
        result, history = evolve(population, self.make_toolbox(), generations=0)
        self.assertEqual([ind.fitness.values for ind in result], [(1.0,), (2.0,)])
        self.assertEqual(history.select("gen", "nevals"), ([0], [2]))

    def test_elitism_keeps_best_when_selection_chooses_worse(self):
        population = [creator.TestIndividual([0, 0]), creator.TestIndividual([1, 1])]
        result, history = evolve(population, self.make_toolbox(), generations=2, elite_count=1)
        self.assertEqual(len(result), 2)
        self.assertEqual(max(ind.fitness.values[0] for ind in result), 2.0)
        self.assertEqual(history.select("gen"), [0, 1, 2])

    def test_invalid_configuration_is_rejected(self):
        population = [creator.TestIndividual([0, 0])]
        for kwargs in ({"generations": -1}, {"elite_count": 2}, {"crossover_probability": 1.1}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                evolve(population, self.make_toolbox(), **kwargs)

    def test_domain_mutation_is_evaluated_without_mutating_input(self):
        population = [creator.TestIndividual([0, 0])]
        toolbox = self.make_toolbox()

        def mutate(individual):
            individual[0] = 1
            return (individual,)

        toolbox.register("mutate", mutate)
        result, history = evolve(population, toolbox, mutation_probability=1.0)
        self.assertEqual(list(result[0]), [1, 0])
        self.assertEqual(result[0].fitness.values, (1.0,))
        self.assertEqual(list(population[0]), [0, 0])
        self.assertFalse(population[0].fitness.valid)
        self.assertEqual(history.select("nevals"), [1, 1])


if __name__ == "__main__":
    unittest.main()
