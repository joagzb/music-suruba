import unittest

from evo_music.music.evolution import evolve_section
from test_music_seeds import seed


class MusicEvolutionTests(unittest.TestCase):
    def test_selects_best_seed_with_supplied_fitness(self):
        lower = seed()
        higher = seed()
        higher["genes"]["melody_midi"] = [72, 74, 76, 79]
        winner, history = evolve_section(
            [lower, higher], lambda individual: sum(individual["genes"]["melody_midi"]),
            population_size=2, generations=0, elite_count=1,
        )
        self.assertEqual(winner["genes"]["melody_midi"], [72, 74, 76, 79])
        self.assertEqual(history.select("gen"), [0])

    def test_rejects_mixed_section_roles(self):
        first, second = seed(), seed()
        second["metadata"]["role"] = "chorus"
        with self.assertRaises(ValueError):
            evolve_section([first, second], lambda individual: 0.0, population_size=2)

    def test_runs_a_generation_without_changing_input(self):
        original = seed()
        winner, history = evolve_section(
            [original], lambda individual: sum(individual["genes"]["melody_midi"]),
            population_size=3, generations=1, mutation_probability=1.0, elite_count=1,
        )
        self.assertEqual(original, seed())
        self.assertEqual(len(winner["genes"]["melody_midi"]), 4)
        self.assertEqual(history.select("gen"), [0, 1])


if __name__ == "__main__":
    unittest.main()
