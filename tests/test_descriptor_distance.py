import copy
import unittest

from test_genotype import genotype

from music.fitness.distance import musical_distance


class DescriptorDistanceTests(unittest.TestCase):
    def test_identical_genotypes_have_zero_distance(self):
        value = genotype()
        self.assertEqual(musical_distance(value, copy.deepcopy(value)), 0)

    def test_musical_distance_is_symmetric_and_bounded(self):
        left, right = genotype(), genotype()
        right["macro"]["pitch_class"] = (left["macro"]["pitch_class"] + 6) % 12
        right["rhythm"]["mel_euclidean"]["rot"] = 3
        right["contour_timbre"]["timbre_profile"]["brightness"] = 0
        forward = musical_distance(left, right)
        self.assertGreater(forward, 0)
        self.assertLessEqual(forward, 1)
        self.assertAlmostEqual(forward, musical_distance(right, left))
