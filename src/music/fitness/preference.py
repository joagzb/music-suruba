from __future__ import annotations

from typing import TYPE_CHECKING

from DataContraints import EXACT_MATCH_DISTANCE_THRESHOLD, INVERSE_DISTANCE_SMOOTHING, NEIGHBOR_COUNT_CANDIDATES
from music.distance import musical_distance

if TYPE_CHECKING:
    from music.types import MusicData

type RatedDistance = tuple[float, float]


def build_distance_matrix(songs: list[MusicData]) -> list[list[float]]:
    distances = []
    for source_song in songs:
        row = []
        for target_song in songs:
            row.append(musical_distance(source_song["genotype"], target_song["genotype"]))  # noqa: PERF401
        distances.append(row)

    return distances


def predict_from_neighbors(rated_distances: list[RatedDistance], neighbor_count: int) -> float:
    """Average exact matches if present; otherwise weight neighbors by inverse distance."""
    ordered_neighbors = sorted(rated_distances)
    exact_match_ratings = []
    for distance, rating in ordered_neighbors:
        if distance < EXACT_MATCH_DISTANCE_THRESHOLD:
            exact_match_ratings.append(rating)

    if exact_match_ratings:
        return sum(exact_match_ratings) / len(exact_match_ratings)

    nearest_neighbors = ordered_neighbors[:neighbor_count]
    weights = []
    weighted_ratings = []
    for distance, rating in nearest_neighbors:
        weight = 1 / (distance + INVERSE_DISTANCE_SMOOTHING)
        weights.append(weight)
        weighted_ratings.append(weight * rating)

    return sum(weighted_ratings) / sum(weights)


def calculate_neighbor_validation_errors(ratings: list[float], distances: list[list[float]]) -> dict[str, float]:
    """Evaluate each supported neighbor count while holding out one song at a time."""
    song_count = len(ratings)
    candidate_counts = set()
    for neighbor_count in NEIGHBOR_COUNT_CANDIDATES:
        candidate_counts.add(min(neighbor_count, song_count - 1))

    mean_errors = {}
    for neighbor_count in sorted(candidate_counts):
        errors = []
        for held_out_index, held_out_rating in enumerate(ratings):
            training_neighbors = []
            for training_index, training_rating in enumerate(ratings):
                if held_out_index != training_index:
                    training_neighbors.append((distances[held_out_index][training_index], training_rating))

            predicted_rating = predict_from_neighbors(training_neighbors, neighbor_count)
            errors.append(abs(held_out_rating - predicted_rating))

        mean_errors[str(neighbor_count)] = sum(errors) / song_count

    return mean_errors
