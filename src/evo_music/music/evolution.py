"""Connect symbolic seed sections to the generic evolutionary engine."""

import copy
from collections.abc import Callable, Sequence
from typing import Any

from deap import base, tools

from evo_music.evolution.engine import evolve
from evo_music.music.operators import crossover, mutate_pitch


class _Fitness(base.Fitness):
    weights = (1.0,)


class _Individual(dict):
    def __init__(self, value: dict[str, Any]) -> None:
        super().__init__(copy.deepcopy(value))
        self.fitness = _Fitness()


def evolve_section(
    seeds: Sequence[dict[str, Any]],
    fitness: Callable[[dict[str, Any]], float],
    *,
    population_size: int = 80,
    generations: int = 100,
    crossover_probability: float = 0.8,
    mutation_probability: float = 0.05,
    elite_count: int = 2,
) -> tuple[dict[str, Any], tools.Logbook]:
    """Evolve one section using validated seeds and a caller-supplied scorer.

    Seeds must all share a section role. The scorer returns a scalar to
    maximize. This adapter does not yet implement tonal repair or fitness.
    """
    if not seeds:
        raise ValueError("seeds must not be empty")
    if not isinstance(population_size, int) or population_size < len(seeds):
        raise ValueError("population_size must be at least the number of seeds")
    if len({seed["metadata"]["role"] for seed in seeds}) != 1:
        raise ValueError("all seeds must have the same section role")
    if any(seed["metadata"]["mode"] not in ("major", "minor") for seed in seeds):
        raise ValueError("evolution supports major and minor modes")

    population = [_Individual(seeds[index % len(seeds)]) for index in range(population_size)]
    toolbox = base.Toolbox()
    toolbox.register("evaluate", lambda individual: (fitness(individual),))
    toolbox.register("select", tools.selTournament, tournsize=3)
    toolbox.register("mate", crossover)
    toolbox.register("mutate", mutate_pitch)
    final, history = evolve(
        population, toolbox, generations=generations,
        crossover_probability=crossover_probability,
        mutation_probability=mutation_probability, elite_count=elite_count,
    )
    return dict(tools.selBest(final, 1)[0]), history
