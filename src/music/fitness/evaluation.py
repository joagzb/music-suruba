from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

import DataContraints
from music.distance import musical_distance
from music.validators import validate_genotype

if TYPE_CHECKING:
    from music.types import MusicData, UserRatingConsolidator


def _is_finite_number_in_range(value: object, min_value: float, max_value: float) -> bool:
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(value) and min_value <= value <= max_value


def normalize_rating(rating: float) -> float:
    """Linearly map a rating from [1, 10] to [0, 1]."""
    if not _is_finite_number_in_range(rating, DataContraints.RATING_MIN, DataContraints.RATING_MAX):
        raise ValueError("rating must be finite and in [1, 10]")

    return (rating - DataContraints.RATING_MIN) / (DataContraints.RATING_MAX - DataContraints.RATING_MIN)


def hybrid_score(
    interactive: float, rules: float, imitation: float, *, weights: Sequence[float] = DataContraints.HYBRID_WEIGHTS
) -> float:
    """Combine three normalized component scores using normalized weights."""
    components = (interactive, rules, imitation)
    for component in components:
        if not _is_finite_number_in_range(component, DataContraints.FITNESS_MIN, DataContraints.FITNESS_MAX):
            raise ValueError("fitness components must be finite and in [0, 1]")

    if len(weights) != len(components):
        raise ValueError("weights must contain three finite values in [0, 1]")
    for weight in weights:
        if not _is_finite_number_in_range(weight, DataContraints.FITNESS_MIN, DataContraints.FITNESS_MAX):
            raise ValueError("weights must contain three finite values in [0, 1]")

    if not math.isclose(
        sum(weights), DataContraints.FITNESS_MAX, rel_tol=0.0, abs_tol=DataContraints.WEIGHT_SUM_TOLERANCE
    ):
        raise ValueError("weights must sum to one")

    weighted_scores = []
    for weight, score in zip(weights, components, strict=True):
        weighted_scores.append(weight * score)

    return sum(weighted_scores)


def score_music_descriptor(
    record: MusicData, *, preference_model: UserRatingConsolidator, references: list[MusicData]
) -> float:
    """Score a descriptor and record the prediction and its fitness components."""
    genotype = record["genotype"]
    predicted_rating = preference_model.predict(genotype)
    preference_score = normalize_rating(predicted_rating)
    validate_genotype(genotype)
    rules_score = DataContraints.FITNESS_MAX

    distances = []
    for reference in references:
        distances.append(musical_distance(genotype, reference))  # noqa: PERF401

    imitation_score = 1 - min(distances)
    score = hybrid_score(preference_score, rules_score, imitation_score)

    record["predicted_rating"] = predicted_rating
    record["fitness_components"] = {"preference": preference_score, "rules": rules_score, "imitation": imitation_score}

    return score


def build_fitness_evaluator(
    rating_consolidator: UserRatingConsolidator, references: list[MusicData]
) -> Callable[[MusicData], float]:
    """Evaluate individuals against the same ratings and references throughout the run."""

    def evaluate_fitness(individual: MusicData) -> float:
        score = score_music_descriptor(individual, preference_model=rating_consolidator, references=references)
        if not math.isfinite(score):
            raise ValueError("Fitness must be finite")

        return score

    return evaluate_fitness
