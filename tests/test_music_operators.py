import copy
import random
import unittest
from unittest.mock import Mock

from test_music_seeds import seed

from music.steps import crossover, mutate_music, mutate_pitch


class MusicOperatorTests(unittest.TestCase):
    def test_mutation_moves_boundary_values_inward(self):
        class SelectField:
            def __init__(self, field):
                self.field = field

            def choice(self, values):
                if isinstance(values[0], str):
                    return self.field
                return values[0]

            def randrange(self, stop):
                return stop - 1

        for field in ("dynamics", "timbre"):
            for boundary, expected in ((0, 1), (127, 126)):
                with self.subTest(field=field, boundary=boundary):
                    individual = seed()
                    individual["genes"]["dynamics_velocity"] = [boundary] * 4
                    individual["genes"]["timbre_gm_program"] = boundary
                    mutate_music(individual, rng=SelectField(field))
                    if field == "dynamics":
                        actual = individual["genes"]["dynamics_velocity"][-1]
                    else:
                        actual = individual["genes"]["timbre_gm_program"]
                    self.assertEqual(actual, expected)

    def test_mutation_rejects_unsupported_mode_before_random_choice(self):
        individual = seed()
        individual["metadata"]["mode"] = "dorian"
        before = copy.deepcopy(individual)
        rng = Mock()
        with self.assertRaisesRegex(ValueError, "supports major and minor modes"):
            mutate_music(individual, rng=rng)
        self.assertEqual(individual, before)
        self.assertEqual(rng.mock_calls, [])

    def test_music_mutation_varies_pitch_dynamics_and_timbre_safely(self):
        rng = random.Random(17)
        changed = set()
        for _ in range(120):
            individual = seed()
            before = copy.deepcopy(individual)
            (result,) = mutate_music(individual, rng=rng)
            self.assertIs(result, individual)
            genes = result["genes"]
            self.assertEqual(genes["rhythm_beats"], before["genes"]["rhythm_beats"])
            self.assertEqual(genes["harmony_chords"], before["genes"]["harmony_chords"])
            if genes["melody_midi"] != before["genes"]["melody_midi"]:
                changed.add("pitch")
            if genes["dynamics_velocity"] != before["genes"]["dynamics_velocity"]:
                changed.add("dynamics")
            if genes["timbre_gm_program"] != before["genes"]["timbre_gm_program"]:
                changed.add("timbre")
            for value in genes["dynamics_velocity"]:
                self.assertGreaterEqual(value, 0)
                self.assertLessEqual(value, 127)
            self.assertGreaterEqual(genes["timbre_gm_program"], 0)
            self.assertLessEqual(genes["timbre_gm_program"], 127)
        self.assertEqual(changed, {"pitch", "dynamics", "timbre"})

    def test_crossover_reports_bad_left_duration_before_missing_right_duration(self):
        left = seed()
        right = seed()
        left["genes"]["harmony_chords"][0]["duration_beats"] = "bad"
        del right["genes"]["harmony_chords"][0]["duration_beats"]
        before = copy.deepcopy((left, right))

        try:
            with self.assertRaises(ValueError) as error:
                crossover(left, right)
            self.assertEqual(
                str(error.exception), "Invalid literal for Fraction: 'bad'"
            )
        finally:
            self.assertEqual((left, right), before)

    def test_crossover_swaps_only_at_shared_chord_and_note_boundary(self):
        left, right = seed(), seed()
        left["genes"]["harmony_chords"] = [
            {"root_pc": 0, "quality": "maj", "duration_beats": 2},
            {"root_pc": 7, "quality": "maj", "duration_beats": 2},
        ]
        right["genes"]["harmony_chords"] = copy.deepcopy(
            left["genes"]["harmony_chords"]
        )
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
        self.assertEqual(
            individual["genes"]["rhythm_beats"], before["genes"]["rhythm_beats"]
        )
        self.assertNotEqual(
            individual["genes"]["melody_midi"], before["genes"]["melody_midi"]
        )
        for note in individual["genes"]["melody_midi"]:
            self.assertIn(note % 12, {0, 2, 4, 5, 7, 9, 11})


if __name__ == "__main__":
    unittest.main()
