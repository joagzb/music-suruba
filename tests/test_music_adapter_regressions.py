import copy
import math
import unittest
from unittest.mock import patch

from test_music_seeds import seed

from config.ga_config import GAConfig
from music.musicGA import evolve_music


class MusicAdapterRegressions(unittest.TestCase):
    def test_original_scores_survive_elite_copies_when_roulette_weights_tie(self):
        lower = seed()
        higher = seed()
        lower["chromosome_id"] = "lower"
        higher["chromosome_id"] = "higher"
        songs = [lower, higher]
        original = copy.deepcopy(songs)

        def score(song):
            if song["chromosome_id"] == "lower":
                return -math.ulp(0.0)
            return 0.0

        config = GAConfig(
            generations=3,
            elite_count=1,
            crossover_probability=0,
            mutation_probability=0,
        )
        with (
            patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config),
            patch("GA.ga.roulette_wheel_selection", return_value=0),
        ):
            winner, history = evolve_music(songs, score)

        self.assertEqual(winner["chromosome_id"], "higher")
        self.assertEqual(history.select("nevals"), [2, 0, 0, 0])
        self.assertEqual(songs, original)

    def test_real_single_song_default_uses_independent_copies(self):
        song = seed()
        original = copy.deepcopy(song)
        seen = []

        def score(candidate):
            seen.append(candidate)
            candidate["audit"] = [1]
            return -2.0

        winner, history = evolve_music([song], score)
        self.assertEqual(history.select("gen"), list(range(11)))
        self.assertEqual(history[0]["nevals"], 2)
        self.assertIsNot(seen[0]["genes"], seen[1]["genes"])
        self.assertEqual(winner["audit"], [1])
        self.assertEqual(song, original)
