"""Normalized hybrid-fitness aggregation."""

import math
from collections.abc import Sequence

import DataContraints


def _finite_number(value: object) -> bool:
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


def normalize_rating(rating: float) -> float:
    """Linearly map a rating from [1, 10] to [0, 1]."""
    if not _finite_number(rating):
        raise ValueError("rating must be finite and in [1, 10]")
    if not DataContraints.RATING_MIN <= rating <= DataContraints.RATING_MAX:
        raise ValueError("rating must be finite and in [1, 10]")
    return (rating - DataContraints.RATING_MIN) / (
        DataContraints.RATING_MAX - DataContraints.RATING_MIN
    )


def hybrid_score(
    interactive: float,
    rules: float,
    imitation: float,
    *,
    weights: Sequence[float] = DataContraints.HYBRID_WEIGHTS,
) -> float:
    """Combine three normalized component scores using normalized weights."""
    components = (interactive, rules, imitation)
    for value in components:
        if not _finite_number(value):
            raise ValueError("fitness components must be finite and in [0, 1]")
        if not DataContraints.FITNESS_MIN <= value <= DataContraints.FITNESS_MAX:
            raise ValueError("fitness components must be finite and in [0, 1]")
    if len(weights) != 3:
        raise ValueError("weights must contain three finite values in [0, 1]")
    for weight in weights:
        if not _finite_number(weight):
            raise ValueError("weights must contain three finite values in [0, 1]")
        if not DataContraints.FITNESS_MIN <= weight <= DataContraints.FITNESS_MAX:
            raise ValueError("weights must contain three finite values in [0, 1]")
    if not math.isclose(sum(weights), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("weights must sum to one")
    weighted_scores = []
    for weight, score in zip(weights, components, strict=True):
        weighted_scores.append(weight * score)
    return sum(weighted_scores)
