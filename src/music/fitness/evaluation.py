"""Evaluate descriptors and preserve actual versus predicted ratings."""

import math
from collections.abc import Callable

from music.fitness.distance import musical_distance
from music.fitness.hybrid import hybrid_score, normalize_rating
from music.fitness.preference import PreferenceModel
from music.fitness.references import top_reference_indices
from music.fitness.rules import rule_score
from music.types import MusicData


class MusicEvaluator:
    def __init__(self, songs: list[MusicData]) -> None:
        self.model = PreferenceModel(songs)
        ratings = []
        for song in songs:
            ratings.append(song["user_rating"])
        self.references = []
        for index in top_reference_indices(ratings):
            self.references.append(songs[index]["genotype"])

    def __call__(self, record: MusicData) -> float:
        g = record["genotype"]
        predicted = self.model.predict(g)
        preference = normalize_rating(predicted)
        rules = rule_score(g)
        distances = []
        for reference in self.references:
            distances.append(musical_distance(g, reference))
        imitation = 1 - min(distances)
        score = hybrid_score(preference, rules, imitation)
        record["predicted_rating"] = predicted
        record["fitness_components"] = {
            "preference": preference,
            "rules": rules,
            "imitation": imitation,
        }
        return score


def evaluate_music(
    individual: MusicData, fitness: Callable[[MusicData], float]
) -> float:
    score = fitness(individual)
    if not math.isfinite(score):
        raise ValueError("Fitness must be finite")
    return score
