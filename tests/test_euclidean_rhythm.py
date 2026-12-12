import unittest

from music.euclidean import euclidean_rhythm


class EuclideanRhythmTests(unittest.TestCase):
    def test_eight_steps_three_pulses_are_evenly_distributed(self):
        pattern = euclidean_rhythm(3, 8)
        self.assertEqual(len(pattern), 8)
        self.assertEqual(sum(pattern), 3)
        positions = []
        for index, value in enumerate(pattern):
            if value:
                positions.append(index)
        gaps = []
        for index in range(3):
            gap = (positions[(index + 1) % 3] - positions[index]) % 8
            gaps.append(gap)
        self.assertEqual(sorted(gaps), [2, 3, 3])

    def test_rotation_and_supported_grids(self):
        for grid in (8, 12, 16):
            for pulses in range(2, grid):
                base = euclidean_rhythm(pulses, grid)
                self.assertEqual((len(base), sum(base)), (grid, pulses))
                rotated = euclidean_rhythm(pulses, grid, rotation=1)
                self.assertEqual(rotated, base[-1:] + base[:-1])

    def test_invalid_parameters_are_rejected(self):
        for arguments in ((1, 8, 0), (8, 8, 0), (3, 10, 0), (3, 8, 8)):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                euclidean_rhythm(*arguments)


if __name__ == "__main__":
    unittest.main()
