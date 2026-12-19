import contextlib
import copy
import io
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from deap import base

from config.ga_config import GAConfig
from GA.ga import evolve
from music.transform import refresh_features
from music.musicGA import evolve_music


def rated_songs():
    example_path = Path(__file__).resolve().parents[1] / "data" / "example.json"
    example = json.loads(example_path.read_text(encoding="utf-8"))
    songs = []
    for index in range(3):
        song = copy.deepcopy(example)
        song["individual_id"] = f"seed_{index}"
        song["genotype"]["macro"]["pitch_class"] = index
        song["user_rating"] = 7 + index
        refresh_features(song)
        songs.append(song)
    return songs


class MusicEntrypointTests(unittest.TestCase):
    def test_music_evolution_returns_scored_final_child_with_provenance(self):
        songs = rated_songs()
        original = copy.deepcopy(songs)
        config = GAConfig(
            generations=1,
            elite_count=0,
            crossover_probability=0,
            mutation_probability=1,
        )
        random_state = random.getstate()
        numpy_state = np.random.get_state()
        try:
            random.seed(17)
            np.random.seed(17)
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                winner, history, details = evolve_music(songs)
        finally:
            random.setstate(random_state)
            np.random.set_state(numpy_state)
        self.assertEqual(songs, original)
        self.assertEqual(history.select("gen"), [0, 1])
        self.assertEqual(winner["generation"], 1)
        self.assertTrue(winner["parent_ids"])
        self.assertIsNone(winner["user_rating"])
        self.assertIn("fitness_components", winner)
        self.assertTrue(details["lineage"])

    def test_main_reads_dataset_and_prints_music_descriptor(self):
        import main

        songs = rated_songs()
        with tempfile.TemporaryDirectory() as directory:
            dataset = Path(directory) / "songs.json"
            dataset.write_text(json.dumps(songs), encoding="utf-8")
            output = io.StringIO()
            random_state = random.getstate()
            numpy_state = np.random.get_state()
            try:
                random.seed(1)
                np.random.seed(1)
                with contextlib.redirect_stdout(output):
                    main.main([str(dataset)])
            finally:
                random.setstate(random_state)
                np.random.set_state(numpy_state)
        result = json.loads(output.getvalue())
        self.assertIn("genotype", result)
        self.assertGreater(result["generation"], 0)
        self.assertTrue(result["parent_ids"])

    def test_crossover_records_both_parents_for_each_child(self):
        songs = rated_songs()
        for index, song in enumerate(songs):
            song["genotype"]["harmony"]["harmonic_complexity"] = index / 4
            refresh_features(song)
        config = GAConfig(
            generations=1,
            elite_count=0,
            crossover_probability=1,
            mutation_probability=1,
        )
        random_state = random.getstate()
        try:
            random.seed(17)
            with patch("GA.ga.roulette_wheel_selection", side_effect=[0, 1, 2]):
                with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                    _winner, _history, details = evolve_music(songs)
        finally:
            random.setstate(random_state)
        self.assertEqual(details["lineage"][0]["parent_ids"], ["seed_0", "seed_1"])
        self.assertEqual(details["lineage"][1]["parent_ids"], ["seed_0", "seed_1"])
        self.assertEqual(details["lineage"][2]["parent_ids"], ["seed_2"])

    def test_main_requires_a_dataset(self):
        import main

        with self.assertRaises(ValueError):
            main.main([])

    def test_child_id_does_not_collide_with_seed_id(self):
        songs = rated_songs()[:2]
        songs[0]["individual_id"] = "gen1_child_000"
        config = GAConfig(crossover_probability=0, mutation_probability=1)

        def score(_song, **_context):
            return 1.0

        with (
            patch("GA.ga.roulette_wheel_selection", return_value=0),
            patch("music.steps.random.choice", side_effect=["mode", "mode"]),
        ):
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                with patch("music.fitness.evaluation.score_music_descriptor", side_effect=score):
                    winner, _history, _details = evolve_music(songs)
        self.assertEqual(winner["parent_ids"], ["gen1_child_000"])
        self.assertNotIn(winner["individual_id"], {"gen1_child_000", "seed_1"})

    def test_children_matching_seed_genotypes_are_eligible(self):
        config = GAConfig(crossover_probability=1, mutation_probability=0)

        def score(_song, **_context):
            return 1.0

        for value in (0.0, -0.0):
            songs = rated_songs()[:2]
            songs[1]["genotype"] = copy.deepcopy(songs[0]["genotype"])
            songs[0]["genotype"]["harmony"]["harmonic_complexity"] = 0
            songs[1]["genotype"]["harmony"]["harmonic_complexity"] = value
            songs[0]["genotype"]["contour_timbre"]["note_density"] = 0
            songs[1]["genotype"]["contour_timbre"]["note_density"] = value
            for song in songs:
                refresh_features(song)
            with (
                self.subTest(value=value),
                patch("GA.ga.roulette_wheel_selection", side_effect=[0, 1]),
                patch("music.steps.random.randint", return_value=1),
                patch("music.steps.random.sample", return_value=["harmony"]),
            ):
                with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                    with patch("music.fitness.evaluation.score_music_descriptor", side_effect=score):
                        winner, _history, _details = evolve_music(songs)
            self.assertEqual(winner["genotype"], songs[0]["genotype"])

    def test_child_ids_remain_unique_across_generations(self):
        songs = []
        for identifier in (
            "gen1_child_000",
            "gen1_child_000_1",
            "gen2_child_000",
            "gen2_child_000_1",
        ):
            song = copy.deepcopy(rated_songs()[0])
            song["individual_id"] = identifier
            songs.append(song)
        original = copy.deepcopy(songs)
        config = GAConfig(
            generations=2, crossover_probability=0, mutation_probability=0.5
        )

        def score(_song, **_context):
            return 1.0

        with (
            patch(
                "GA.ga.roulette_wheel_selection", side_effect=[0, 0, 0, 0, 0, 1, 2, 3]
            ),
            patch(
                "GA.steps.random.random", side_effect=[0.9] * 2 + [0.0] * 4 + [0.9] * 6
            ),
            patch("music.steps.random.choice", return_value="mode"),
        ):
            with patch("music.musicGA.MUSIC_DEFAULT_CONFIG", config):
                with patch("music.fitness.evaluation.score_music_descriptor", side_effect=score):
                    _winner, history, details = evolve_music(songs)
        self.assertEqual(songs, original)
        self.assertEqual(history.select("nevals"), [4, 4, 4])
        lineage = details["lineage"]
        ids = set()
        for entry in lineage:
            self.assertNotIn(entry["individual_id"], ids)
            ids.add(entry["individual_id"])
        for song in songs:
            self.assertNotIn(song["individual_id"], ids)
        self.assertEqual(lineage[4]["individual_id"], "gen2_child_000_2")
        self.assertEqual(lineage[4]["parent_ids"], ["gen1_child_000_2"])

    def test_offspring_factory_invalidates_cached_fitness(self):
        class Fitness(base.Fitness):
            weights = (1.0,)

        class Individual(list):
            def __init__(self):
                super().__init__([2])
                self.fitness = Fitness()

        def prepare(clone, generation, index):
            self.assertEqual((generation, index), (1, 0))
            clone[0] = 9
            return clone

        def score(individual):
            return (individual[0],)

        def crossover(left, right):
            return left, right

        def mutation(individual):
            return (individual,)

        final, history = evolve(
            [Individual()],
            fitness_function=score,
            crossover=crossover,
            mutation=mutation,
            config=GAConfig(crossover_probability=0, mutation_probability=0),
            offspring_factory=prepare,
        )
        self.assertEqual(final[0].fitness.values, (9.0,))
        self.assertEqual(history.select("nevals"), [1, 1])

        parent = Individual()
        parent.fitness.values = (2.0,)

        def replacement(_clone, _generation, _index):
            individual = Individual()
            individual[0] = 12
            individual.fitness.values = (77.0,)
            return individual

        config = GAConfig(crossover_probability=0, mutation_probability=0)
        plain, plain_history = evolve(
            [parent],
            fitness_function=score,
            crossover=crossover,
            mutation=mutation,
            config=config,
        )
        prepared, prepared_history = evolve(
            [parent],
            fitness_function=score,
            crossover=crossover,
            mutation=mutation,
            config=config,
            offspring_factory=replacement,
        )
        self.assertEqual(plain[0].fitness.values, (2.0,))
        self.assertEqual(plain_history.select("nevals"), [0, 0])
        self.assertEqual(prepared[0].fitness.values, (12.0,))
        self.assertEqual(prepared_history.select("nevals"), [0, 1])
        self.assertEqual(parent.fitness.values, (2.0,))


if __name__ == "__main__":
    unittest.main()
