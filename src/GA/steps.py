import copy
import random
from collections.abc import Callable, Sequence
from typing import Any


def preserve_elites(best_individuals: Sequence[Any]) -> list[Any]:
    """Clone the selected elites so variation cannot alter them."""
    elites = []
    for individual in best_individuals:
        elites.append(copy.deepcopy(individual))

    return elites


def clone_parents(parents: Sequence[Any]) -> list[Any]:
    """Clone selected parents before modifying their offspring."""
    offspring = []
    for parent in parents:
        offspring.append(copy.deepcopy(parent))
    return offspring


def apply_crossover(
    offspring: list[Any],
    crossover: Callable[[Any, Any], tuple[Any, Any]],
    probability: float,
) -> None:
    """Cross consecutive offspring pairs and invalidate changed fitness."""
    for right_index in range(1, len(offspring), 2):
        if random.random() < probability:
            left_index = right_index - 1
            left_child, right_child = crossover(
                offspring[left_index], offspring[right_index]
            )
            offspring[left_index] = left_child
            offspring[right_index] = right_child
            del offspring[left_index].fitness.values
            del offspring[right_index].fitness.values


def apply_mutation(
    offspring: list[Any], mutation: Callable[[Any], tuple[Any]], probability: float
) -> None:
    """Mutate children independently and invalidate changed fitness."""
    for index in range(len(offspring)):
        if random.random() < probability:
            (mutated,) = mutation(offspring[index])
            offspring[index] = mutated
            del offspring[index].fitness.values


def replace_population(elites: list[Any], offspring: list[Any]) -> list[Any]:
    """Build the next generation from preserved elites and evaluated offspring."""
    return elites + offspring
