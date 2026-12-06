import os
import subprocess
import sys
import unittest
from pathlib import Path

from deap import base

from evo_music.evolution.engine import evolve


class Fitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, value):
        super().__init__([value])
        self.fitness = Fitness()


class EvolutionWalkthroughRegressionTests(unittest.TestCase):
    def test_demo_rejects_unsupported_arguments(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-m", "evo_music.main", "--unknown-option"],
            cwd=root,
            env=dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1"),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("--unknown-option", result.stderr)

    def test_demo_help_explains_the_generic_example(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-m", "evo_music.main", "--help"],
            cwd=root,
            env=dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1"),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage:", result.stdout)
        self.assertIn("generic", result.stdout.lower())
        self.assertNotIn("Best fitness:", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_cached_fitness_and_duplicate_parents_survive_without_variation(self):
        elite, parent, other = (Individual(value) for value in (1, 2, 3))
        elite.fitness.values = (20,)
        evaluated = []
        selected = []
        toolbox = base.Toolbox()

        def evaluate(item):
            evaluated.append(item[0])
            return (item[0],)

        def select(items, count):
            selected.append((count, [item.fitness.values[0] for item in items]))
            return (items[1],) * count

        toolbox.register("evaluate", evaluate)
        toolbox.register("select", select)
        final, history = evolve(
            (elite, parent, other), toolbox, elite_count=1, crossover_probability=0, mutation_probability=0
        )
        self.assertEqual(evaluated, [2, 3])
        self.assertEqual(selected, [(2, [20, 2, 3])])
        self.assertEqual(history.select("nevals"), [2, 0])
        self.assertEqual(final, [[1], [2], [2]])
        self.assertEqual(len({id(item) for item in final}), 3)
        final[1][0] = 99
        self.assertEqual(final[2], [2])
        self.assertEqual(parent, [2])
        self.assertFalse(parent.fitness.valid)
        self.assertFalse(other.fitness.valid)
