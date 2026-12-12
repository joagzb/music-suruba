import argparse
import random
from collections.abc import Sequence
from typing import Any, cast

import numpy as np
from deap import base, tools

from config.ga_config import DEMO_CONFIG
from GA.ga import evolve


class _Fitness(base.Fitness):  # type: ignore[misc]  # DEAP does not provide type information.
    weights = (1.0,)


class _Individual(list[int]):
    def __init__(self, genes: Sequence[int]) -> None:
        super().__init__(genes)
        self.fitness = _Fitness()


def initialize_population(size: int, gene_count: int) -> list[_Individual]:
    """Create a population of random binary individuals."""
    population = []
    for _ in range(size):
        genes = []
        for _ in range(gene_count):
            genes.append(random.randrange(2))
        individual = _Individual(genes)
        population.append(individual)
    return population


def evaluate_fitness(individual: _Individual) -> tuple[int]:
    """Reward the number of enabled bits in the demonstration chromosome."""
    return (sum(individual),)


def crossover(left: _Individual, right: _Individual) -> tuple[_Individual, _Individual]:
    """Exchange two segments between parents."""
    return cast(tuple[_Individual, _Individual], tools.cxTwoPoint(left, right))


def mutation(individual: _Individual) -> tuple[_Individual]:
    """Flip individual bits with a small per-gene probability."""
    return cast(tuple[_Individual], tools.mutFlipBit(individual, indpb=0.05))


def main() -> None:
    """Run a small generic genetic-algorithm demonstration, not music generation."""
    random_state: Any = random.getstate()
    numpy_random_state = np.random.get_state()
    try:
        random.seed(42)
        np.random.seed(42)
        population = initialize_population(size=20, gene_count=12)
        final, _history = evolve(
            population,
            fitness_function=evaluate_fitness,
            crossover=crossover,
            mutation=mutation,
            config=DEMO_CONFIG,
        )
        best = tools.selBest(final, 1)[0]
        print("Generic genetic algorithm demonstration (not music generation)")
        print(f"Best individual: {list(best)}")
        print(f"Best fitness: {best.fitness.values[0]:g}")
    finally:
        random.setstate(random_state)
        np.random.set_state(numpy_random_state)


if __name__ == "__main__":
    argparse.ArgumentParser(
        description="Run a generic genetic algorithm demonstration (not music generation)."
    ).parse_args()
    main()
