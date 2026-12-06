import unittest

from evo_music.music.rhythm_metrics import wnbd


class WnbdTests(unittest.TestCase):
    def test_on_beat_and_offbeat_non_crossing(self):
        self.assertEqual(wnbd([(0.0, 0.5), (0.25, 0.25)]), 2.0)

    def test_crossing_next_beat_is_weighted_twice(self):
        self.assertEqual(wnbd([(0.75, 0.5)]), 8.0)

    def test_note_ending_beyond_second_beat_uses_other_case(self):
        self.assertEqual(wnbd([(0.75, 1.5)]), 4.0)

    def test_empty_or_invalid_notes_are_rejected(self):
        for events in ([], [(-1, 1)], [(0, 0)], [(float("nan"), 1)]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                wnbd(events)


if __name__ == "__main__":
    unittest.main()
