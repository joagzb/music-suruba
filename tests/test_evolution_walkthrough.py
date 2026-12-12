import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from deap import base

from config.ga_config import GAConfig
from GA.ga import evolve


class MaxFitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, values):
        super().__init__(values)
        self.fitness = MaxFitness()


class EvolutionWalkthroughTests(unittest.TestCase):
    def test_named_evolution_steps_are_importable(self):
        from GA.fitness import evaluate_fitness
        from GA.steps import (
            apply_crossover,
            apply_mutation,
            clone_parents,
            replace_population,
            roulette_wheel_selection,
        )

        for step in (
            evaluate_fitness,
            roulette_wheel_selection,
            clone_parents,
            apply_crossover,
            apply_mutation,
            replace_population,
        ):
            self.assertTrue(callable(step))

    def test_existing_engine_evaluates_selects_crosses_mutates_then_evaluates(self):
        events = []

        def evaluate(individual):
            events.append("evaluate")
            return (sum(individual),)

        def select(scores):
            events.append("select")
            return len(events) - 3

        def crossover(left, right):
            events.append("crossover")
            return left, right

        def mutation(individual):
            events.append("mutation")
            return (individual,)

        original = [Individual([0, 1]), Individual([1, 1])]
        with patch("GA.ga.roulette_wheel_selection", side_effect=select):
            final, history = evolve(
                original,
                fitness_function=evaluate,
                crossover=crossover,
                mutation=mutation,
                config=GAConfig(generations=1, crossover_probability=1, mutation_probability=1),
            )
        self.assertEqual(
            events,
            [
                "evaluate",
                "evaluate",
                "select",
                "select",
                "crossover",
                "mutation",
                "mutation",
                "evaluate",
                "evaluate",
            ],
        )
        self.assertEqual(history.select("nevals"), [2, 2])
        result_values = []
        for item in final:
            result_values.append(list(item))
        self.assertEqual(result_values, [[0, 1], [1, 1]])
        for item in original:
            self.assertFalse(item.fitness.valid)

    def test_main_runs_a_labeled_generic_demo(self):
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run(
            [sys.executable, "-m", "main"],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertIn("Generic genetic algorithm demonstration", result.stdout)
        self.assertIn("Best individual:", result.stdout)
        self.assertIn("Best fitness:", result.stdout)


if __name__ == "__main__":
    unittest.main()
