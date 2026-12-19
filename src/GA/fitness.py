import math
from collections.abc import Callable, Sequence
from numbers import Real
from typing import Any, Protocol


class FitnessValue(Protocol):
    valid: bool
    values: tuple[float, ...]
    weights: tuple[float, ...]


class IndividualWithFitness(Protocol):
    fitness: FitnessValue


def evaluate_fitness(population: Sequence[Any], fitness_function: Callable[[Any], float | tuple[float, ...]]) -> int:
    """Evaluate individuals with invalid fitness and return the evaluation count."""
    unevaluated_individuals = []
    for individual in population:
        if not individual.fitness.valid:
            unevaluated_individuals.append(individual)  # noqa: PERF401

    for individual in unevaluated_individuals:
        value = fitness_function(individual)
        if isinstance(value, Real):
            individual.fitness.values = (value,)
        else:
            individual.fitness.values = value

    for individual in population:
        validate_fitness(individual)

    return len(unevaluated_individuals)


def validate_fitness(individual: IndividualWithFitness) -> float:
    """Check the single-objective fitness required for roulette selection."""
    if not individual.fitness.valid or len(individual.fitness.values) != 1:
        raise ValueError("each individual must have one valid maximizing fitness")
    if individual.fitness.weights[0] <= 0:
        raise ValueError("each individual must have one valid maximizing fitness")

    score = individual.fitness.values[0]
    if not math.isfinite(score) or score < 0:
        raise ValueError("fitness values must be finite and nonnegative")

    return float(score)
