import copy
import unittest
from unittest.mock import patch

from test_genotype import seed

from config.ga_config import GAConfig
from music.features import refresh_features
from music.musicGA import evolve_music


class MusicAdapterRegressions(unittest.TestCase):
    def test_best_novel_offspring_uses_fitness_not_population_order(self):
        first, second = seed("first"), seed("second")
        first["genotype"]["macro"]["pitch_class"] = 0
        second["genotype"]["macro"]["pitch_class"] = 9
        refresh_features(first)
        refresh_features(second)
        songs = [first, second]
        original = copy.deepcopy(songs)

        def score(song):
            return 0.2 if song["genotype"]["macro"]["pitch_class"] == 0 else 0.8

        config = GAConfig(crossover_probability=0, mutation_probability=1)
        with (
            patch("GA.ga.roulette_wheel_selection", side_effect=[0, 1]),
            patch("music.steps.random.choice", return_value="mode"),
        ):
            winner, history = evolve_music(songs, score, config=config)
        self.assertEqual(winner["parent_ids"], ["second"])
        self.assertEqual(history.select("nevals"), [2, 2])
        self.assertEqual(songs, original)

    def test_nonfinite_score_does_not_change_original_songs(self):
        songs = [seed("first"), seed("second")]
        original = copy.deepcopy(songs)

        def score(_song):
            return float("inf")

        with self.assertRaisesRegex(ValueError, "Fitness must be finite"):
            evolve_music(songs, score)
        self.assertEqual(songs, original)
