"""Normalized hybrid-fitness aggregation."""

import math
from collections.abc import Sequence

from evo_music import DataContraints as limits

def _finite_number(value: float) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def normalize_rating(rating: float) -> float:
    """Linearly map a rating from [1, 10] to [0, 1]."""
    if not _finite_number(rating) or not limits.RATING_MIN <= rating <= limits.RATING_MAX:
        raise ValueError("rating must be finite and in [1, 10]")
    return (rating - limits.RATING_MIN) / (limits.RATING_MAX - limits.RATING_MIN)


def hybrid_score(
    interactive: float,
    rules: float,
    imitation: float,
    *,
    weights: Sequence[float] = limits.HYBRID_WEIGHTS,
) -> float:
    """Combine three normalized component scores using normalized weights."""
    components = (interactive, rules, imitation)
    if any(not _finite_number(value) or not limits.FITNESS_MIN <= value <= limits.FITNESS_MAX for value in components):
        raise ValueError("fitness components must be finite and in [0, 1]")
    if len(weights) != 3 or any(not _finite_number(weight) or not limits.FITNESS_MIN <= weight <= limits.FITNESS_MAX for weight in weights):
        raise ValueError("weights must contain three finite values in [0, 1]")
    if not math.isclose(sum(weights), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("weights must sum to one")
    return sum(weight * score for weight, score in zip(weights, components))
