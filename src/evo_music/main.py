"""Run a small generic genetic-algorithm demonstration, not music generation."""

import argparse
import random
from collections.abc import Sequence
from typing import Any, cast

from deap import base, tools

from evo_music.evolution.engine import evolve


class _Fitness(base.Fitness):  # type: ignore[misc]  # DEAP does not provide type information.
    weights = (1.0,)


class _Individual(list[int]):
    def __init__(self, genes: Sequence[int]) -> None:
        super().__init__(genes)
        self.fitness = _Fitness()


def initialize_population(size: int, gene_count: int) -> list[_Individual]:
    """Create a population of random binary individuals."""
    return [_Individual([random.randrange(2) for _ in range(gene_count)]) for _ in range(size)]


def evaluate_fitness(individual: _Individual) -> tuple[int]:
    """Reward the number of enabled bits in the demonstration chromosome."""
    return (sum(individual),)


def select_parents(population: Sequence[_Individual], count: int) -> list[_Individual]:
    """Select parents by tournament."""
    return cast(list[_Individual], tools.selTournament(population, count, tournsize=3))


def crossover(left: _Individual, right: _Individual) -> tuple[_Individual, _Individual]:
    """Exchange two segments between parents."""
    return cast(tuple[_Individual, _Individual], tools.cxTwoPoint(left, right))


def mutation(individual: _Individual) -> tuple[_Individual]:
    """Flip individual bits with a small per-gene probability."""
    return cast(tuple[_Individual], tools.mutFlipBit(individual, indpb=0.05))


def main() -> None:
    """Run a deterministic demonstration of the generic evolution engine."""
    random_state: Any = random.getstate()
    try:
        random.seed(42)
        population = initialize_population(size=20, gene_count=12)
        toolbox = base.Toolbox()
        toolbox.register("evaluate", evaluate_fitness)
        toolbox.register("select", select_parents)
        toolbox.register("mate", crossover)
        toolbox.register("mutate", mutation)
        final, _history = evolve(
            population, toolbox, generations=20, crossover_probability=0.8, mutation_probability=0.2, elite_count=1
        )
        best = tools.selBest(final, 1)[0]
        print("Generic genetic algorithm demonstration (not music generation)")
        print(f"Best individual: {list(best)}")
        print(f"Best fitness: {best.fitness.values[0]:g}")
    finally:
        random.setstate(random_state)


if __name__ == "__main__":
    argparse.ArgumentParser(
        description="Run a generic genetic algorithm demonstration (not music generation)."
    ).parse_args()
    main()
