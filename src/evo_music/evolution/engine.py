"""A domain-independent generational engine built on DEAP."""

from collections.abc import Sequence
from typing import Any

from deap import base, tools

from evo_music.evolution.steps import (
    crossover_and_mutation,
    evaluate_fitness,
    preserve_elites,
    replace_population,
    select_parents,
)


def evolve(
    population: Sequence[Any],
    toolbox: base.Toolbox,
    *,
    generations: int = 1,
    crossover_probability: float = 0.8,
    mutation_probability: float = 0.05,
    elite_count: int = 0,
) -> tuple[list[Any], tools.Logbook]:
    """Evolve a population using caller-supplied DEAP operators.

    The toolbox must provide select, mate, mutate, and evaluate operators.
    Individuals need DEAP-compatible fitness objects. The input population is
    cloned before evolution; the returned population and logbook are separate.
    """
    if not population:
        raise ValueError("population must not be empty")
    if not isinstance(generations, int) or generations < 0:
        raise ValueError("generations must be a non-negative integer")
    if not isinstance(elite_count, int) or not 0 <= elite_count <= len(population):
        raise ValueError("elite_count must be between zero and population size")
    if not 0 <= crossover_probability <= 1 or not 0 <= mutation_probability <= 1:
        raise ValueError("variation probabilities must be between zero and one")

    current = [toolbox.clone(individual) for individual in population]
    logbook = tools.Logbook()
    logbook.header = ["gen", "nevals"]

    logbook.record(gen=0, nevals=evaluate_fitness(current, toolbox))
    for generation in range(1, generations + 1):
        elites = preserve_elites(current, toolbox, elite_count)
        parents = select_parents(current, toolbox, len(current) - elite_count)
        offspring = crossover_and_mutation(parents, toolbox, crossover_probability, mutation_probability)
        evaluations = evaluate_fitness(offspring, toolbox)
        current = replace_population(elites, offspring)
        logbook.record(gen=generation, nevals=evaluations)
    return current, logbook
