import os
import subprocess
import sys
import unittest
from pathlib import Path

from deap import base

from evo_music.evolution.engine import evolve


class MaxFitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, values):
        super().__init__(values)
        self.fitness = MaxFitness()


class EvolutionWalkthroughTests(unittest.TestCase):
    def test_named_evolution_steps_are_importable(self):
        from evo_music.evolution.steps import (
            crossover_and_mutation,
            evaluate_fitness,
            replace_population,
            select_parents,
        )

        for step in (evaluate_fitness, select_parents, crossover_and_mutation, replace_population):
            self.assertTrue(callable(step))

    def test_existing_engine_evaluates_selects_crosses_mutates_then_evaluates(self):
        events = []
        toolbox = base.Toolbox()

        def evaluate(individual):
            events.append("evaluate")
            return (sum(individual),)

        def select(population, count):
            events.append("select")
            return population[:count]

        def crossover(left, right):
            events.append("crossover")
            return left, right

        def mutation(individual):
            events.append("mutation")
            return (individual,)

        toolbox.register("evaluate", evaluate)
        toolbox.register("select", select)
        toolbox.register("mate", crossover)
        toolbox.register("mutate", mutation)
        original = [Individual([0, 1]), Individual([1, 1])]
        final, history = evolve(original, toolbox, generations=1, crossover_probability=1, mutation_probability=1)
        self.assertEqual(
            events, ["evaluate", "evaluate", "select", "crossover", "mutation", "mutation", "evaluate", "evaluate"]
        )
        self.assertEqual(history.select("nevals"), [2, 2])
        self.assertEqual([list(item) for item in final], [[0, 1], [1, 1]])
        self.assertFalse(any(item.fitness.valid for item in original))

    def test_main_runs_a_labeled_generic_demo(self):
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run(
            [sys.executable, "-m", "evo_music.main"], cwd=root, env=env, capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("Generic genetic algorithm demonstration", result.stdout)
        self.assertIn("Best individual:", result.stdout)
        self.assertIn("Best fitness:", result.stdout)


if __name__ == "__main__":
    unittest.main()
