import copy
import unittest
from unittest.mock import patch

from test_genotype import seed

from config.ga_config import GAConfig
from music.fitness.evaluation import evaluate_music
from music.musicGA import evolve_music
from music.steps import mutate_music


def constant_score(_individual):
    return 0.5


class MusicEvolutionTests(unittest.TestCase):
    def test_adapter_runs_music_mutation_on_each_offspring(self):
        songs = [seed("first"), seed("second")]
        original = copy.deepcopy(songs)
        config = GAConfig(crossover_probability=0, mutation_probability=1)
        with (
            patch("music.musicGA.mutate_music", wraps=mutate_music) as mutate,
            patch("music.steps.random.choice", return_value="mode"),
        ):
            winner, history = evolve_music(songs, constant_score, config=config)
        self.assertEqual(mutate.call_count, 2)
        self.assertEqual(history.select("nevals"), [2, 2])
        self.assertEqual(winner["generation"], 1)
        self.assertEqual(songs, original)

    def test_evaluator_returns_finite_scalar_score(self):
        self.assertEqual(evaluate_music(seed(), constant_score), 0.5)

        def nonfinite(_individual):
            return float("nan")

        with self.assertRaisesRegex(ValueError, "Fitness must be finite"):
            evaluate_music(seed(), nonfinite)

    def test_evolution_rejects_negative_fitness(self):
        def negative(_individual):
            return -0.25

        with self.assertRaisesRegex(ValueError, "nonnegative"):
            evolve_music([seed("first"), seed("second")], negative)

    def test_duplicate_ids_and_single_seed_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "At least two"):
            evolve_music([seed()], constant_score)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            evolve_music([seed(), seed()], constant_score)

    def test_zero_generations_cannot_return_a_novel_child(self):
        songs = [seed("first"), seed("second")]
        original = copy.deepcopy(songs)
        with self.assertRaisesRegex(ValueError, "No novel child"):
            evolve_music(songs, constant_score, config=GAConfig(generations=0))
        self.assertEqual(songs, original)
