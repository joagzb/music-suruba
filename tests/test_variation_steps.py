import random
import unittest

from deap import algorithms, base, tools

from GA.steps import apply_crossover, apply_mutation, clone_parents


class MaxFitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, values):
        super().__init__(values)
        self.fitness = MaxFitness()
        self.fitness.values = (sum(values),)


class VariationStepsTests(unittest.TestCase):
    def test_separate_steps_match_deap_for_odd_and_duplicate_parents(self):
        toolbox = base.Toolbox()
        toolbox.register("mate", tools.cxOnePoint)
        toolbox.register("mutate", tools.mutFlipBit, indpb=0.5)
        parent = Individual([1, 0, 1, 0])
        parents = [parent, parent, Individual([0, 1, 0, 1])]
        for crossover_probability, mutation_probability in ((0, 0), (1, 1), (0.6, 0.3)):
            with self.subTest(
                crossover_probability=crossover_probability,
                mutation_probability=mutation_probability,
            ):
                random.seed(41)
                expected = algorithms.varAnd(
                    parents, toolbox, crossover_probability, mutation_probability
                )
                expected_state = random.getstate()
                random.seed(41)
                offspring = clone_parents(parents)
                apply_crossover(offspring, toolbox.mate, crossover_probability)
                apply_mutation(offspring, toolbox.mutate, mutation_probability)
                self.assertEqual(offspring, expected)
                actual_fitness_validity = []
                for item in offspring:
                    actual_fitness_validity.append(item.fitness.valid)
                expected_fitness_validity = []
                for item in expected:
                    expected_fitness_validity.append(item.fitness.valid)
                self.assertEqual(actual_fitness_validity, expected_fitness_validity)
                self.assertEqual(random.getstate(), expected_state)
                identities = set()
                for item in offspring:
                    identities.add(id(item))
                self.assertEqual(len(identities), 3)
                self.assertEqual(parent, [1, 0, 1, 0])
                self.assertTrue(parent.fitness.valid)

    def test_crossover_and_mutation_are_independent(self):
        calls = []
        toolbox = base.Toolbox()

        def mate(left, right):
            calls.append("crossover")
            return left, right

        def mutate(individual):
            calls.append("mutation")
            return (individual,)

        toolbox.register("mate", mate)
        toolbox.register("mutate", mutate)
        offspring = clone_parents([Individual([1]), Individual([0])])
        apply_crossover(offspring, toolbox.mate, 1.0)
        self.assertEqual(calls, ["crossover"])
        apply_mutation(offspring, toolbox.mutate, 1.0)
        self.assertEqual(calls, ["crossover", "mutation", "mutation"])


if __name__ == "__main__":
    unittest.main()
