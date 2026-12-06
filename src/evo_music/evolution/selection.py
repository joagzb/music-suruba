"""Sigma scaling and stochastic universal sampling for DEAP individuals."""

import math
import random
from collections.abc import Sequence
from statistics import fmean, pstdev
from typing import Any


def sigma_scale(scores: Sequence[float], *, c: float = 2.0) -> list[float]:
    """Apply nonnegative Forrest sigma scaling to finite scalar scores."""
    if not scores or not all(math.isfinite(value) for value in scores):
        raise ValueError("scores must be a nonempty sequence of finite values")
    if not math.isfinite(c) or c <= 0:
        raise ValueError("c must be positive and finite")
    if all(score == scores[0] for score in scores):
        return [1.0] * len(scores)
    mean = fmean(scores)
    sigma = pstdev(scores, mu=mean)
    if sigma == 0:
        return [1.0] * len(scores)
    return [max(0.0, 1.0 + (score - mean) / (c * sigma)) for score in scores]


def stochastic_universal_sample(population: Sequence[Any], count: int, *, rng: Any = random) -> list[Any]:
    """Select references with sigma-scaled fitness and evenly spaced pointers."""
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("count must be a non-negative integer")
    if count == 0:
        return []
    if not population:
        raise ValueError("population must not be empty")
    if any(not individual.fitness.valid or len(individual.fitness.values) != 1 for individual in population):
        raise ValueError("each individual must have one valid fitness value")
    weights = sigma_scale([individual.fitness.values[0] for individual in population])
    spacing = sum(weights) / count
    start = rng.random() * spacing
    selected = []
    index = 0
    cumulative = weights[0]
    for pointer_index in range(count):
        pointer = start + pointer_index * spacing
        while index < len(population) - 1 and (cumulative <= pointer or weights[index] == 0):
            index += 1
            cumulative += weights[index]
        selected.append(population[index])
    return selected
