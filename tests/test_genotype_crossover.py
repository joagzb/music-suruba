import copy
import unittest

from test_genotype import genotype

from music.steps import crossover_sections


def parent(degrees):
    value = genotype()
    value["block_a"]["form_pattern"] = "ABAB"
    value["sections"] = [
        {"label": "A", "start_bar": 0, "end_bar": 1},
        {"label": "B", "start_bar": 1, "end_bar": 3},
        {"label": "A", "start_bar": 3, "end_bar": 4},
        {"label": "B", "start_bar": 4, "end_bar": 6},
    ]
    bars = []
    for degree in degrees:
        bars.append({"degree": degree, "quality": "M", "ext": "none"})
    value["block_b"]["bars"] = bars
    return value


class GenotypeCrossoverTests(unittest.TestCase):
    def test_multiple_cuts_swap_complete_sections_without_mutating_parents(self):
        left = parent(["I", "I", "I", "I", "I", "I"])
        right = parent(["V", "V", "V", "V", "V", "V"])
        left_before, right_before = copy.deepcopy(left), copy.deepcopy(right)
        child_a, child_b = crossover_sections(left, right, cuts=[1, 4])
        degrees_a = []
        for bar in child_a["block_b"]["bars"]:
            degrees_a.append(bar["degree"])
        degrees_b = []
        for bar in child_b["block_b"]["bars"]:
            degrees_b.append(bar["degree"])
        self.assertEqual(degrees_a, ["I", "V", "V", "V", "I", "I"])
        self.assertEqual(degrees_b, ["V", "I", "I", "I", "V", "V"])
        self.assertEqual((left, right), (left_before, right_before))
        self.assertEqual(child_a["block_c"], left["block_c"])
        self.assertEqual(child_b["block_c"], right["block_c"])

    def test_rejects_cuts_inside_sections_and_unsorted_cuts(self):
        left, right = parent(["I"] * 6), parent(["V"] * 6)
        for cuts in ([2], [4, 1], [1, 1], [0], [6]):
            with self.subTest(cuts=cuts), self.assertRaises(ValueError):
                crossover_sections(left, right, cuts=cuts)

    def test_rejects_incompatible_or_invalid_section_layout(self):
        left, right = parent(["I"] * 6), parent(["V"] * 6)
        right["sections"][1]["start_bar"] = 2
        with self.assertRaises(ValueError):
            crossover_sections(left, right, cuts=[1])
        right = parent(["V"] * 6)
        right["block_a"]["pitch_class"] = 2
        with self.assertRaises(ValueError):
            crossover_sections(left, right, cuts=[1])


if __name__ == "__main__":
    unittest.main()
