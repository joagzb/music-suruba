import unittest

from evo_music.DataContraints import (
    BPM_MAX, BPM_MIN, CHORD_TONE_BIAS_MAX, CHORD_TONE_BIAS_MIN,
    CONTOUR_DIRECTIONS, ELITE_COUNTS, GRID_SIZES, MIDI_MAX, MIDI_MIN,
    PITCH_CLASS_MAX, PITCH_CLASS_MIN, POPULATION_SIZE,
)


class DataConstraintsTests(unittest.TestCase):
    def test_constants_match_requested_domains(self):
        self.assertEqual((PITCH_CLASS_MIN, PITCH_CLASS_MAX), (0, 11))
        self.assertEqual((BPM_MIN, BPM_MAX), (65, 165))
        self.assertEqual((CHORD_TONE_BIAS_MIN, CHORD_TONE_BIAS_MAX), (0.5, 0.9))
        self.assertEqual(GRID_SIZES, (8, 12, 16))
        self.assertEqual(CONTOUR_DIRECTIONS, (-2, -1, 0, 1, 2))
        self.assertEqual((MIDI_MIN, MIDI_MAX), (0, 127))
        self.assertEqual((POPULATION_SIZE, ELITE_COUNTS), (30, (1, 2)))


if __name__ == "__main__":
    unittest.main()
