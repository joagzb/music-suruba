import copy
from collections.abc import Sequence
from typing import Any, Protocol

from deap import base

from DataContraints import MIN_RATED_SONGS
from music.distance import musical_distance
from music.fitness.preference import (
    build_distance_matrix,
    calculate_neighbor_validation_errors,
    predict_from_neighbors,
)

type MusicData = dict[str, Any]


class MusicIndividual(dict[str, Any]):
    class Fitness(base.Fitness):  # type: ignore[misc]  # DEAP has no typing metadata.
        weights = (1.0,)

    def __init__(self, record: dict[str, Any]) -> None:
        super().__init__(copy.deepcopy(record))
        self.fitness = self.Fitness()


class RandomSource(Protocol):
    """The random operations required by descriptor variation."""

    def choice[Item](self, sequence: Sequence[Item], /) -> Item: ...

    def sample[Item](self, population: Sequence[Item], sample_size: int, /) -> list[Item]: ...

    def randint(self, min_value: int, max_value: int, /) -> int: ...

    def randrange(self, stop: int, /) -> int: ...


class UserRatingConsolidator:
    """Predict ratings from nearby seeds and record exploratory validation errors."""

    def __init__(self, songs: list[MusicData]) -> None:
        if len(songs) < MIN_RATED_SONGS:
            raise ValueError("At least two rated songs required")

        self.songs = list(songs)
        song_count = len(songs)

        ratings: list[float] = []
        for song in songs:
            ratings.append(song["user_rating"])  # noqa: PERF401

        self.mean = sum(ratings) / song_count
        baseline_errors = []
        for rating in ratings:
            training_mean = (self.mean * song_count - rating) / (song_count - 1)
            baseline_errors.append(abs(rating - training_mean))

        distances = build_distance_matrix(songs)
        baseline_error = sum(baseline_errors) / song_count
        neighbor_errors = calculate_neighbor_validation_errors(ratings, distances)
        selected_count = min(neighbor_errors, key=neighbor_errors.__getitem__)
        self.neighbor_count = int(selected_count)
        self.diagnostics: MusicData = {
            "baseline_mae": baseline_error,
            "knn_mae": neighbor_errors,
            "selected_k": self.neighbor_count,
            "beats_baseline": neighbor_errors[selected_count] < baseline_error,
            "note": "Exploratory LOO used for k selection; not an independent test.",
        }

    def predict(self, genotype: MusicData) -> float:
        """Predict a rating on the same scale as the training ratings."""
        rated_distances = []
        for song in self.songs:
            distance = musical_distance(genotype, song["genotype"])
            rated_distances.append((distance, song["user_rating"]))

        return predict_from_neighbors(rated_distances, self.neighbor_count)
