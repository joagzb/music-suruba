import math
from collections.abc import Callable, Sequence
from typing import Any, Protocol


class FitnessValue(Protocol):
    valid: bool
    values: tuple[float, ...]
    weights: tuple[float, ...]


class IndividualWithFitness(Protocol):
    fitness: FitnessValue


def evaluate_fitness(
    population: Sequence[Any], fitness_function: Callable[[Any], tuple[float, ...]]
) -> int:
    """Evaluate individuals with invalid fitness and return the evaluation count."""
    invalid = []
    for individual in population:
        if not individual.fitness.valid:
            invalid.append(individual)

    for individual in invalid:
        individual.fitness.values = fitness_function(individual)

    for individual in population:
        validate_fitness(individual)

    return len(invalid)


def validate_fitness(individual: IndividualWithFitness) -> float:
    """Check the single-objective fitness required for roulette selection."""
    if not individual.fitness.valid:
        raise ValueError("each individual must have one valid maximizing fitness")
    if len(individual.fitness.values) != 1:
        raise ValueError("each individual must have one valid maximizing fitness")
    if individual.fitness.weights[0] <= 0:
        raise ValueError("each individual must have one valid maximizing fitness")

    score = individual.fitness.values[0]
    if not math.isfinite(score):
        raise ValueError("fitness values must be finite and nonnegative")
    if score < 0:
        raise ValueError("fitness values must be finite and nonnegative")

    return float(score)
