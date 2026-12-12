import copy
import math
from collections.abc import Callable, Sequence
from typing import Any

from deap import tools

from config.ga_config import DEFAULT_GA_CONFIG, GAConfig
from GA.fitness import evaluate_fitness
from GA.steps import (
    apply_crossover,
    apply_mutation,
    clone_parents,
    preserve_elites,
    replace_population,
    roulette_wheel_selection,
)


def evolve(
    population: Sequence[Any],
    *,
    fitness_function: Callable[[Any], tuple[float, ...]],
    crossover: Callable[[Any, Any], tuple[Any, Any]],
    mutation: Callable[[Any], tuple[Any]],
    config: GAConfig = DEFAULT_GA_CONFIG,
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
        eligible = []
        ages_by_identity = {}
        for individual, age in zip(current_generation, elite_ages):
            if age < config.max_elite_generations:
                eligible.append(individual)
                ages_by_identity[id(individual)] = age

        selected_elites = tools.selBest(eligible, min(config.elite_count, len(eligible)))
        elites = preserve_elites(selected_elites)
        next_elite_ages = []
        for individual in selected_elites:
            next_elite_ages.append(ages_by_identity[id(individual)] + 1)

        parents = []
        parent_count = len(current_generation) - len(elites)
        if parent_count > 0:
            scores = []
            for individual in current_generation:
                scores.append(float(individual.fitness.values[0]))
            total_fitness = sum(scores)
            if not math.isfinite(total_fitness):
                raise ValueError("total fitness must be finite")
            if total_fitness == 0:
                for index in range(len(scores)):
                    scores[index] = 1.0
            for _ in range(parent_count):
                index = roulette_wheel_selection(scores)
                parents.append(current_generation[index])

        offspring = clone_parents(parents)
        apply_crossover(offspring, crossover, config.crossover_probability)
        apply_mutation(offspring, mutation, config.mutation_probability)
        evaluations = evaluate_fitness(offspring, fitness_function)
        current_generation = replace_population(elites, offspring)

        elite_ages = next_elite_ages + [0] * len(offspring)
        
        logbook.record(gen=generation, nevals=evaluations)

    return current_generation, logbook
