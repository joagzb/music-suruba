import unittest

from music.fitness.evaluation import hybrid_score, normalize_rating


class HybridFitnessTests(unittest.TestCase):
    def test_baseline_weights_combine_components(self):
        self.assertAlmostEqual(hybrid_score(0.5, 0.8, 0.2), 0.47)
        self.assertEqual(hybrid_score(0, 0, 0), 0)
        self.assertAlmostEqual(hybrid_score(1, 1, 1), 1)

    def test_custom_weights_and_invalid_values(self):
        self.assertAlmostEqual(hybrid_score(1, 0, 0, weights=(0.2, 0.3, 0.5)), 0.2)
        for kwargs in ({"weights": (0.4, 0.3, 0.4)}, {"weights": (1.1, -0.1, 0.0)}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                hybrid_score(1, 1, 1, **kwargs)
        with self.assertRaises(ValueError):
            hybrid_score(float("nan"), 0, 0)

    def test_ratings_rescale_endpoints_and_reject_invalid(self):
        self.assertEqual(normalize_rating(1), 0)
        self.assertEqual(normalize_rating(10), 1)
        self.assertEqual(normalize_rating(5.5), 0.5)
        for invalid in (0, 11, float("nan"), True):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                normalize_rating(invalid)


if __name__ == "__main__":
    unittest.main()
