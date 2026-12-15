import copy
import math
from collections.abc import Callable, Sequence
from typing import Any

from deap import tools

from config.ga_config import DEFAULT_GA_CONFIG, GAConfig
from GA.fitness import evaluate_fitness
from GA.helpers import roulette_wheel_selection
from GA.steps import (
    apply_crossover,
    apply_mutation,
    clone_parents,
    preserve_elites,
    replace_population,
)


def _copy_eligible_elites(
    population: list[Any], ages: list[int], config: GAConfig
) -> tuple[list[Any], list[int]]:
    eligible = []
    ages_by_identity = {}
    for individual, age in zip(population, ages, strict=False):
        if age < config.max_elite_generations:
            eligible.append(individual)
            ages_by_identity[id(individual)] = age
    selected = tools.selBest(eligible, min(config.elite_count, len(eligible)))
    copied = preserve_elites(selected)
    next_ages = []
    for individual in selected:
        next_ages.append(ages_by_identity[id(individual)] + 1)
    return copied, next_ages


def _select_parents(population: list[Any], count: int) -> list[Any]:
    parents = []
    if count > 0:
        scores = []
        for individual in population:
            scores.append(float(individual.fitness.values[0]))
        total_fitness = sum(scores)
        if not math.isfinite(total_fitness):
            raise ValueError("total fitness must be finite")
        if total_fitness == 0:
            for index in range(len(scores)):
                scores[index] = 1.0
        for _ in range(count):
            index = roulette_wheel_selection(scores)
            parents.append(population[index])
    return parents


def evolve(
    population: Sequence[Any],
    *,
    fitness_function: Callable[[Any], tuple[float, ...]],
    crossover: Callable[[Any, Any], tuple[Any, Any]],
    mutation: Callable[[Any], tuple[Any]],
    config: GAConfig = DEFAULT_GA_CONFIG,
    offspring_factory: Callable[[Any, int, int], Any] | None = None,
) -> tuple[list[Any], tools.Logbook]:
    if not population:
        raise ValueError("population must not be empty")
    if config.elite_count > len(population):
        raise ValueError("elite_count must be between zero and population size")

    current_generation = []
    for individual in population:
        current_generation.append(copy.deepcopy(individual))
    elite_ages = [0] * len(current_generation)

    logbook = tools.Logbook()
    logbook.header = ["gen", "nevals"]
    logbook.record(gen=0, nevals=evaluate_fitness(current_generation, fitness_function))

    for generation in range(1, config.generations + 1):
        elites, next_elite_ages = _copy_eligible_elites(
            current_generation, elite_ages, config
        )
        parent_count = len(current_generation) - len(elites)
        parents = _select_parents(current_generation, parent_count)

        offspring = clone_parents(parents)
        if offspring_factory is not None:
            for index, individual in enumerate(offspring):
                offspring[index] = offspring_factory(individual, generation, index)
                del offspring[index].fitness.values
        apply_crossover(offspring, crossover, config.crossover_probability)
        apply_mutation(offspring, mutation, config.mutation_probability)
        evaluations = evaluate_fitness(offspring, fitness_function)
        current_generation = replace_population(elites, offspring)

        elite_ages = next_elite_ages + [0] * len(offspring)

        logbook.record(gen=generation, nevals=evaluations)

    return current_generation, logbook
