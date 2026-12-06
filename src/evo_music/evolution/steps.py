"""Named steps used by the generic generational evolution engine."""

from collections.abc import Sequence
from typing import Any, cast

from deap import algorithms, base, tools


def evaluate_fitness(population: Sequence[Any], toolbox: base.Toolbox) -> int:
    """Evaluate individuals with invalid fitness and return the evaluation count."""
    invalid = [individual for individual in population if not individual.fitness.valid]
    for individual, fitness in zip(invalid, toolbox.map(toolbox.evaluate, invalid)):
        individual.fitness.values = fitness
    return len(invalid)


def preserve_elites(population: Sequence[Any], toolbox: base.Toolbox, count: int) -> list[Any]:
    """Clone the best individuals so variation cannot alter them."""
    return [toolbox.clone(individual) for individual in tools.selBest(population, count)]


def select_parents(population: Sequence[Any], toolbox: base.Toolbox, count: int) -> list[Any]:
    """Select parents with the caller's registered selection operator."""
    return cast(list[Any], toolbox.select(population, count))


def crossover_and_mutation(
    parents: Sequence[Any], toolbox: base.Toolbox, crossover_probability: float, mutation_probability: float
) -> list[Any]:
    """Clone parents, then run DEAP's crossover and mutation steps in order."""
    return cast(list[Any], algorithms.varAnd(parents, toolbox, crossover_probability, mutation_probability))


def replace_population(elites: list[Any], offspring: list[Any]) -> list[Any]:
    """Build the next generation from preserved elites and evaluated offspring."""
    return elites + offspring
