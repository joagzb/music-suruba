import unittest

from music.fitness.references import top_reference_indices


class ReferenceSelectionTests(unittest.TestCase):
    def test_selects_top_quartile_or_rating_at_least_seven(self):
        ratings = [1, 2, 3, 4, 5, 6, 6.5, 7, 8, 9, 10, 10]
        self.assertEqual(top_reference_indices(ratings), [7, 8, 9, 10, 11])

    def test_top_quartile_includes_ties_even_below_seven(self):
        self.assertEqual(
            top_reference_indices([1, 2, 3, 4, 4, 4, 4, 4]), [3, 4, 5, 6, 7]
        )

    def test_invalid_ratings_are_rejected(self):
        for values in ([], [0], [11], [True]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                top_reference_indices(values)


if __name__ == "__main__":
    unittest.main()
