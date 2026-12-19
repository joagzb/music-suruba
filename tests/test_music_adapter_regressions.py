import copy
import unittest
from unittest.mock import patch

from test_genotype import seed

from config.ga_config import GAConfig
from music.transform import refresh_features
from music.musicGA import evolve_music


class MusicAdapterRegressions(unittest.TestCase):
    def test_roulette_can_select_the_lower_scoring_final_child(self):
        first, second = seed("first"), seed("second")
        first["genotype"]["macro"]["pitch_class"] = 0
        second["genotype"]["macro"]["pitch_class"] = 9
        refresh_features(first)
        refresh_features(second)
        songs = [first, second]
        original = copy.deepcopy(songs)

        def score(song, **_context):
            return 0.2 if song["genotype"]["macro"]["pitch_class"] == 0 else 0.8

        config = GAConfig(crossover_probability=0, mutation_probability=1)
        with (
            patch("GA.ga.roulette_wheel_selection", side_effect=[0, 1]),
            patch("music.steps.random.choice", return_value="mode"),
            patch("music.musicGA.roulette_wheel_selection", return_value=0) as select_winner,
        ):
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                with patch("music.fitness.evaluation.score_music_descriptor", side_effect=score):
                    winner, history, _details = evolve_music(songs)
        select_winner.assert_called_once_with([0.2, 0.8])
        self.assertEqual(winner["parent_ids"], ["first"])
        self.assertEqual(history.select("nevals"), [2, 2])
        self.assertEqual(songs, original)

    def test_final_wheel_excludes_older_elites_and_uses_uniform_zero_weights(self):
        songs = [seed("first"), seed("second"), seed("third")]
        config = GAConfig(generations=2, elite_count=1, crossover_probability=0, mutation_probability=0)

        def score(song, **_context):
            return 1.0 if song["generation"] == 1 else 0.0

        with (
            patch("GA.ga.roulette_wheel_selection", return_value=0),
            patch("music.musicGA.roulette_wheel_selection", return_value=1) as select_winner,
        ):
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                with patch("music.fitness.evaluation.score_music_descriptor", side_effect=score):
                    winner, _, details = evolve_music(songs)

        select_winner.assert_called_once_with([1.0, 1.0])
        self.assertEqual(details["best_overall"]["generation"], 1)
        self.assertEqual(winner["generation"], 2)

    def test_nonfinite_score_does_not_change_original_songs(self):
        songs = [seed("first"), seed("second")]
        original = copy.deepcopy(songs)

        def score(_song, **_context):
            return float("inf")

        with self.assertRaisesRegex(ValueError, "Fitness must be finite"):
            with patch("music.fitness.evaluation.score_music_descriptor", side_effect=score):
                evolve_music(songs)
        self.assertEqual(songs, original)
