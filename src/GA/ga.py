import math
from collections.abc import Callable, Sequence
from typing import Any

from deap import tools

from config.ga_config import DEFAULT_GA_CONFIG, GAConfig
from GA.fitness import evaluate_fitness
from GA.helpers import roulette_wheel_selection
from GA.steps import apply_crossover, apply_mutation, clone_parents, preserve_elites, replace_population


def _select_and_copy_elites(
    population: list[Any], elite_ages: list[int], config: GAConfig
) -> tuple[list[Any], list[int]]:
    eligible_individuals = []
    ages_by_identity = {}
    for individual, age in zip(population, elite_ages, strict=False):
        if age < config.max_elite_generations:
            eligible_individuals.append(individual)
            ages_by_identity[id(individual)] = age

    selected_elites = tools.selBest(eligible_individuals, min(config.elite_count, len(eligible_individuals)))
    elites = preserve_elites(selected_elites)
    next_elite_ages = []
    for individual in selected_elites:
        next_elite_ages.append(ages_by_identity[id(individual)] + 1)  # noqa: PERF401

    return elites, next_elite_ages


def _select_parents(population: list[Any], parent_count: int) -> list[Any]:
    if parent_count <= 0:
        return []

    weights = []
    for individual in population:
        weights.append(float(individual.fitness.values[0]))  # noqa: PERF401

    total_fitness = sum(weights)
    if not math.isfinite(total_fitness):
        raise ValueError("total fitness must be finite")

    if total_fitness == 0:
        weights = [1.0] * len(weights)

    parents = []
    for _ in range(parent_count):
        selected_index = roulette_wheel_selection(weights)
        parents.append(population[selected_index])

    return parents


def evolve(
    population: Sequence[Any],
    *,
    fitness_function: Callable[[Any], float | tuple[float, ...]],
    crossover: Callable[[Any, Any], tuple[Any, Any]],
    mutation: Callable[[Any], tuple[Any]],
    config: GAConfig = DEFAULT_GA_CONFIG,
    offspring_factory: Callable[[Any, int, int], Any] | None = None,
) -> tuple[list[Any], tools.Logbook]:
    """Evolve a copied population and return the final generation and evaluation log."""
    if not population:
        raise ValueError("population must not be empty")
    if config.elite_count > len(population):
        raise ValueError("elite_count must be between zero and population size")

    current_generation = clone_parents(population)
    elite_ages = [0] * len(current_generation)

    logbook = tools.Logbook()
    logbook.header = ["gen", "nevals"]
    logbook.record(gen=0, nevals=evaluate_fitness(current_generation, fitness_function))

    for generation in range(1, config.generations + 1):
        elites, next_elite_ages = _select_and_copy_elites(current_generation, elite_ages, config)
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

        # Offspring start new elite histories even when their genes did not change.
        elite_ages = next_elite_ages + [0] * len(offspring)
        logbook.record(gen=generation, nevals=evaluations)

    return current_generation, logbook
