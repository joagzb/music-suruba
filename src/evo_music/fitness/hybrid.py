"""Normalized hybrid-fitness aggregation."""

import math
from collections.abc import Sequence


def _finite_number(value: float) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def normalize_rating(rating: float) -> float:
    """Linearly map a rating from [1, 10] to [0, 1]."""
    if not _finite_number(rating) or not 1 <= rating <= 10:
        raise ValueError("rating must be finite and in [1, 10]")
    return (rating - 1) / 9


def hybrid_score(
    interactive: float,
    rules: float,
    imitation: float,
    *,
    weights: Sequence[float] = (0.4, 0.3, 0.3),
) -> float:
    """Combine three normalized component scores using normalized weights."""
    components = (interactive, rules, imitation)
    if any(not _finite_number(value) or not 0 <= value <= 1 for value in components):
        raise ValueError("fitness components must be finite and in [0, 1]")
    if len(weights) != 3 or any(not _finite_number(weight) or not 0 <= weight <= 1 for weight in weights):
        raise ValueError("weights must contain three finite values in [0, 1]")
    if not math.isclose(sum(weights), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("weights must sum to one")
    return sum(weight * score for weight, score in zip(weights, components))
