import unittest

from music.repair import repair_pitch, snap_timing


class TimingRepairTests(unittest.TestCase):
    def test_snaps_onset_and_duration_to_bar_grid(self):
        self.assertEqual(snap_timing(0.13, 0.62, n_grid=8, beats_per_bar=4), (0.0, 0.5))
        self.assertEqual(snap_timing(0.25, 0.75, n_grid=8, beats_per_bar=4), (0.5, 1.0))

    def test_preserves_positive_duration(self):
        self.assertEqual(
            snap_timing(0.0, 0.01, n_grid=16, beats_per_bar=4), (0.0, 0.25)
        )

    def test_invalid_inputs_are_rejected(self):
        for kwargs in (
            {"onset": -1, "duration": 1, "n_grid": 8, "beats_per_bar": 4},
            {"onset": 0, "duration": 0, "n_grid": 8, "beats_per_bar": 4},
            {"onset": 0, "duration": 1, "n_grid": 10, "beats_per_bar": 4},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                snap_timing(**kwargs)

    def test_pitch_repair_uses_scale_and_active_chord(self):
        self.assertEqual(
            repair_pitch(61, key_root=0, mode=1, chord_tones=[0, 4, 7]), 60
        )
        self.assertEqual(
            repair_pitch(62, key_root=0, mode=1, chord_tones=[0, 4, 7]), 62
        )
        self.assertEqual(
            repair_pitch(
                62,
                key_root=0,
                mode=1,
                chord_tones=[0, 4, 7],
                unresolved_dissonance=True,
            ),
            60,
        )

    def test_pitch_repair_checks_ranges(self):
        with self.assertRaises(ValueError):
            repair_pitch(60, key_root=0, mode=1, chord_tones=[])


if __name__ == "__main__":
    unittest.main()
