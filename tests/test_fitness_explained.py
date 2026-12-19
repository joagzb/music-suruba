import copy
import unittest

from test_genotype import seed

from music.fitness.evaluation import score_music_descriptor
from music.fitness.references import select_reference_genotypes
from music.transform import build_feature_vector_12d, refresh_features
from music.types import UserRatingConsolidator
from music.validators import validate_record


class FitnessExplanationTests(unittest.TestCase):
    def test_feature_vector_summarizes_genotype_and_is_validated(self):
        record = seed("first")
        original_vector = copy.deepcopy(
            record["phenotype_metrics"]["feature_vector_12d"]
        )
        record["genotype"]["macro"]["bpm_q"] += 1
        with self.assertRaisesRegex(ValueError, "Stale feature vector"):
            validate_record(record, seed=True)
        refresh_features(record)
        validate_record(record, seed=True)
        updated = record["phenotype_metrics"]["feature_vector_12d"]
        self.assertEqual(updated, build_feature_vector_12d(record["genotype"]))
        self.assertNotEqual(updated[2], original_vector[2])

    def test_loudness_metadata_does_not_change_fitness(self):
        songs = [seed("first"), seed("second")]
        low = copy.deepcopy(songs[0])
        high = copy.deepcopy(songs[0])
        low["phenotype_metrics"]["lufs_normalized"] = -14.05
        high["phenotype_metrics"]["lufs_normalized"] = -13.95
        validate_record(low, seed=True)
        validate_record(high, seed=True)
        preference_model = UserRatingConsolidator(songs)
        references = select_reference_genotypes(songs)
        low_score = score_music_descriptor(low, preference_model=preference_model, references=references)
        high_score = score_music_descriptor(high, preference_model=preference_model, references=references)
        self.assertEqual(low_score, high_score)
        self.assertEqual(low["fitness_components"], high["fitness_components"])
