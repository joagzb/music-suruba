import copy
import random
import unittest

from test_music_seeds import seed

from music.steps import crossover, mutate_pitch


class MusicOperatorTests(unittest.TestCase):
    def test_crossover_reports_bad_left_duration_before_missing_right_duration(self):
        left = seed()
        right = seed()
        left["genes"]["harmony_chords"][0]["duration_beats"] = "bad"
        del right["genes"]["harmony_chords"][0]["duration_beats"]
        before = copy.deepcopy((left, right))

        try:
            with self.assertRaises(ValueError) as error:
                crossover(left, right)
            self.assertEqual(str(error.exception), "Invalid literal for Fraction: 'bad'")
        finally:
            self.assertEqual((left, right), before)

    def test_crossover_swaps_only_at_shared_chord_and_note_boundary(self):
        left, right = seed(), seed()
        left["genes"]["harmony_chords"] = [
            {"root_pc": 0, "quality": "maj", "duration_beats": 2},
            {"root_pc": 7, "quality": "maj", "duration_beats": 2},
        ]
        right["genes"]["harmony_chords"] = copy.deepcopy(left["genes"]["harmony_chords"])
        right["genes"]["melody_midi"] = [72, 74, 76, 79]
        crossover(left, right, rng=random.Random(1))
        self.assertEqual(left["genes"]["melody_midi"], [60, 62, 76, 79])
        self.assertEqual(right["genes"]["melody_midi"], [72, 74, 64, 67])
        self.assertEqual(sum(left["genes"]["rhythm_beats"]), 4)

    def test_crossover_leaves_incompatible_seeds_unchanged(self):
        left, right = seed(), seed()
        right["metadata"]["key_root_pc"] = 2
        before = copy.deepcopy((left, right))
        crossover(left, right, rng=random.Random(1))
        self.assertEqual((left, right), before)

    def test_mutation_preserves_rhythm_and_stays_in_scale(self):
        individual = seed()
        before = copy.deepcopy(individual)
        mutate_pitch(individual, rng=random.Random(2))
        self.assertEqual(individual["genes"]["rhythm_beats"], before["genes"]["rhythm_beats"])
        self.assertNotEqual(individual["genes"]["melody_midi"], before["genes"]["melody_midi"])
        for note in individual["genes"]["melody_midi"]:
            self.assertIn(note % 12, {0, 2, 4, 5, 7, 9, 11})


if __name__ == "__main__":
    unittest.main()
