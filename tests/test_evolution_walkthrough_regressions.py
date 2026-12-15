import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from deap import base

from config.ga_config import GAConfig
from GA.ga import evolve


class Fitness(base.Fitness):
    weights = (1.0,)


class Individual(list):
    def __init__(self, value):
        super().__init__([value])
        self.fitness = Fitness()


class EvolutionWalkthroughRegressionTests(unittest.TestCase):
    def test_main_rejects_unsupported_arguments(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-m", "main", "songs.json", "--unknown-option"],
            cwd=root,
            env=dict(
                os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1"
            ),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("--unknown-option", result.stderr)

    def test_main_help_explains_the_music_entrypoint(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-m", "main", "--help"],
            cwd=root,
            env=dict(
                os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1"
            ),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("usage:", result.stdout)
        self.assertIn("music", result.stdout.lower())
        self.assertNotIn("Best fitness:", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_cached_fitness_and_duplicate_parents_survive_without_variation(self):
        elite = Individual(1)
        parent = Individual(2)
        other = Individual(3)
        elite.fitness.values = (20,)
        evaluated = []
        selected = []

        def evaluate(item):
            evaluated.append(item[0])
            return (item[0],)

        def select(scores):
            selected.append(scores)
            return 1

        def crossover(left, right):
            return left, right

        def mutation(item):
            return (item,)

        with patch("GA.ga.roulette_wheel_selection", side_effect=select):
            final, history = evolve(
                (elite, parent, other),
                fitness_function=evaluate,
                crossover=crossover,
                mutation=mutation,
                config=GAConfig(
                    elite_count=1, crossover_probability=0, mutation_probability=0
                ),
            )
        self.assertEqual(evaluated, [2, 3])
        self.assertEqual(selected, [[20, 2, 3], [20, 2, 3]])
        self.assertEqual(history.select("nevals"), [2, 0])
        self.assertEqual(final, [[1], [2], [2]])
        identities = set()
        for item in final:
            identities.add(id(item))
        self.assertEqual(len(identities), 3)
        final[1][0] = 99
        self.assertEqual(final[2], [2])
        self.assertEqual(parent, [2])
        self.assertFalse(parent.fitness.valid)
        self.assertFalse(other.fitness.valid)
