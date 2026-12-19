import copy
import random
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from config.ga_config import GAConfig
from music.fitness.evaluation import score_music_descriptor
from music.fitness.references import select_reference_genotypes
from music.ingest import load_songs_genotypes
from music.musicGA import evolve_music
from music.types import UserRatingConsolidator
from music.validators import validate_record

DATASET = Path(__file__).resolve().parents[1] / "data" / "songs_genotypes.json"


@unittest.skipUnless(DATASET.is_file(), "Local sanitized song dataset is unavailable")
class SanitizedDatasetTests(unittest.TestCase):
    def test_all_rated_records_seed_evolution_without_changing_the_input(self):
        original_bytes = DATASET.read_bytes()
        songs = load_songs_genotypes(DATASET)
        original_songs = copy.deepcopy(songs)
        config = GAConfig(
            generations=1,
            elite_count=0,
            crossover_probability=0,
            mutation_probability=1,
        )
        random_state = random.getstate()
        numpy_state = np.random.get_state()
        try:
            random.seed(17)
            np.random.seed(17)
            with patch("music.steps.random.choice", return_value="mode"):
                with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                    winner, history, _details = evolve_music(songs)
        finally:
            random.setstate(random_state)
            np.random.set_state(numpy_state)
        self.assertEqual(history.select("nevals"), [len(songs), len(songs)])
        self.assertEqual(songs, original_songs)
        self.assertEqual(DATASET.read_bytes(), original_bytes)
        self.assertGreater(winner["generation"], 0)
        self.assertIsNone(winner["user_rating"])
        self.assertTrue(winner["parent_ids"])
        self.assertEqual(
            set(winner["fitness_components"]), {"preference", "rules", "imitation"}
        )
        validate_record(winner)

    def test_listener_rating_changes_preference_for_a_matching_genotype(self):
        songs = load_songs_genotypes(DATASET)[:2]
        self.assertNotEqual(songs[0]["genotype"], songs[1]["genotype"])
        first = copy.deepcopy(songs[0])
        second = copy.deepcopy(songs[1])
        first["user_rating"] = 1
        low_candidate = copy.deepcopy(first)
        training_songs = [first, second]
        score_music_descriptor(
            low_candidate,
            preference_model=UserRatingConsolidator(training_songs),
            references=select_reference_genotypes(training_songs),
        )
        first["user_rating"] = 9
        high_candidate = copy.deepcopy(first)
        score_music_descriptor(
            high_candidate,
            preference_model=UserRatingConsolidator(training_songs),
            references=select_reference_genotypes(training_songs),
        )
        self.assertEqual(low_candidate["predicted_rating"], 1)
        self.assertEqual(high_candidate["predicted_rating"], 9)
        self.assertGreater(
            high_candidate["fitness_components"]["preference"],
            low_candidate["fitness_components"]["preference"],
        )
