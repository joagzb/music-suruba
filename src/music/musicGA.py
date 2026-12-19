# ruff: noqa: N999
import copy
import math
from typing import cast

from deap import tools

from config.ga_config import MUSIC_DEFAULT_CONFIG
from DataContraints import MIN_RATED_SONGS, SEED_GENERATION
from GA.ga import evolve
from GA.helpers import roulette_wheel_selection
from music.fitness.evaluation import build_fitness_evaluator
from music.fitness.references import select_reference_genotypes
from music.steps import apply_crossover, apply_mutation, build_offspring_preparer
from music.types import MusicData, MusicIndividual, UserRatingConsolidator
from music.validators import validate_rated_song_records, validate_record


def _individual_fitness_score(individual: MusicIndividual) -> float:
    return cast(float, individual.fitness.values[0])


def _select_final_generation_child(final_population: list[MusicIndividual], generation: int) -> MusicIndividual:
    candidates = []
    weights = []
    for individual in final_population:
        if individual["generation"] <= SEED_GENERATION:
            continue
        if individual["generation"] != generation:
            continue
        candidates.append(individual)
        weights.append(_individual_fitness_score(individual))

    if not candidates:
        raise ValueError("No child was produced in the final generation")

    total_fitness = sum(weights)
    if total_fitness == 0:
        weights = [1.0] * len(candidates)
    elif not math.isfinite(total_fitness):
        maximum_weight = max(weights)
        for index, weight in enumerate(weights):
            weights[index] = weight / maximum_weight

    return candidates[roulette_wheel_selection(weights)]


def evolve_music(songs: list[MusicData]) -> tuple[MusicData, tools.Logbook, MusicData]:
    """Return the selected descriptor, evolution history, and run details."""
    if len(songs) < MIN_RATED_SONGS:
        raise ValueError("At least two rated songs required")

    used_ids = validate_rated_song_records(songs)
    lineage: list[MusicData] = []
    rating_consolidator = UserRatingConsolidator(songs)
    references = select_reference_genotypes(songs)

    population: list[MusicIndividual] = []
    for song in songs:
        population.append(MusicIndividual(song))  # noqa: PERF401

    final_population, history = evolve(
        population,
        fitness_function=build_fitness_evaluator(rating_consolidator, references),
        crossover=apply_crossover,
        mutation=apply_mutation,
        config=MUSIC_DEFAULT_CONFIG,
        offspring_factory=build_offspring_preparer(used_ids, lineage),
    )

    selected_child = _select_final_generation_child(final_population, MUSIC_DEFAULT_CONFIG.generations)
    winner = copy.deepcopy(dict(selected_child))
    validate_record(winner)

    return (
        winner,
        history,
        {
            "preference_validation": rating_consolidator.diagnostics,
            "lineage": lineage,
            "final_population": final_population,
            "best_overall": max(final_population, key=_individual_fitness_score),
        },
    )
