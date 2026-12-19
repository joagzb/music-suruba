import copy
import unittest
from unittest.mock import patch

from test_genotype import seed

from config.ga_config import GAConfig
from music.musicGA import evolve_music
from music.steps import apply_mutation


class MusicEvolutionTests(unittest.TestCase):
    def test_adapter_runs_music_mutation_on_each_offspring(self):
        songs = [seed("first"), seed("second")]
        original = copy.deepcopy(songs)
        config = GAConfig(crossover_probability=0, mutation_probability=1)
        with (
            patch("music.musicGA.apply_mutation", wraps=apply_mutation) as mutate,
            patch("music.steps.random.choice", return_value="mode"),
        ):
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                winner, history, _details = evolve_music(songs)
        self.assertEqual(mutate.call_count, 2)
        self.assertEqual(history.select("nevals"), [2, 2])
        self.assertEqual(winner["generation"], 1)
        self.assertEqual(songs, original)

    def test_evolution_rejects_negative_fitness(self):
        with (
            patch("music.fitness.evaluation.score_music_descriptor", return_value=-0.25),
            self.assertRaisesRegex(ValueError, "nonnegative"),
        ):
            evolve_music([seed("first"), seed("second")])

    def test_duplicate_ids_and_single_seed_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "At least two"):
            evolve_music([seed()])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            evolve_music([seed(), seed()])

    def test_zero_generations_cannot_return_a_child(self):
        songs = [seed("first"), seed("second")]
        original = copy.deepcopy(songs)
        with self.assertRaisesRegex(ValueError, "No child was produced in the final generation"):
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", GAConfig(generations=0)):
                evolve_music(songs)
        self.assertEqual(songs, original)
