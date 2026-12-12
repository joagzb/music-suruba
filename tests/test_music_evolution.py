import unittest

from test_music_seeds import seed

from config.ga_config import GAConfig
from music.evolution import evolve_section


def melody_score(individual):
    return sum(individual["genes"]["melody_midi"])


def zero_score(individual):
    return 0.0


def negative_score(individual):
    return -0.25


class MusicEvolutionTests(unittest.TestCase):
    def test_signed_weight_mapping_preserves_near_zero_score_order(self):
        lower = seed()
        higher = seed()
        lower["chromosome_id"] = "lower"
        higher["chromosome_id"] = "higher"

        def score(section):
            if section["chromosome_id"] == "lower":
                return 0.3 - (0.1 + 0.2)
            return 0.0

        winner, _ = evolve_section([lower, higher], score, population_size=2, config=GAConfig(generations=0))
        self.assertEqual(winner["chromosome_id"], "higher")

    def test_accepts_signed_music_scores(self):
        original = seed()
        winner, history = evolve_section(
            [original],
            negative_score,
            population_size=3,
            config=GAConfig(generations=1, elite_count=1, crossover_probability=0, mutation_probability=0),
        )
        self.assertEqual(winner, original)
        self.assertEqual(history.select("nevals"), [3, 0])

    def test_selects_best_seed_with_supplied_fitness(self):
        lower = seed()
        higher = seed()
        higher["genes"]["melody_midi"] = [72, 74, 76, 79]
        winner, history = evolve_section(
            [lower, higher],
            melody_score,
            population_size=2,
            config=GAConfig(generations=0, elite_count=1),
        )
        self.assertEqual(winner["genes"]["melody_midi"], [72, 74, 76, 79])
        self.assertEqual(history.select("gen"), [0])

    def test_rejects_mixed_section_roles(self):
        first, second = seed(), seed()
        second["metadata"]["role"] = "chorus"
        with self.assertRaises(ValueError):
            evolve_section([first, second], zero_score, population_size=2)

    def test_runs_a_generation_without_changing_input(self):
        original = seed()
        winner, history = evolve_section(
            [original],
            melody_score,
            population_size=3,
            config=GAConfig(generations=1, mutation_probability=1.0, elite_count=1),
        )
        self.assertEqual(original, seed())
        self.assertEqual(len(winner["genes"]["melody_midi"]), 4)
        self.assertEqual(history.select("gen"), [0, 1])


if __name__ == "__main__":
    unittest.main()
