# ruff: noqa: N999
"""Orchestrate descriptor evolution and preserve individual provenance."""

import copy
import json
from collections.abc import Callable
from typing import Any, cast

from deap import base

from config.ga_config import MUSIC_DEFAULT_CONFIG, GAConfig
from GA.ga import evolve
from music.features import refresh_features
from music.fitness.evaluation import MusicEvaluator, evaluate_music
from music.helper import validate_record
from music.steps import crossover, mutate_music
from music.types import MusicData


class _MusicFitness(base.Fitness):
    weights = (1.0,)


class _MusicIndividual(dict[str, Any]):
    def __init__(self, record: dict[str, Any]) -> None:
        super().__init__(copy.deepcopy(record))
        self.fitness = _MusicFitness()


def make_child[T: MusicData](
    record: T,
    generation: int,
    index: int,
    parents: list[str],
    *,
    child_id: str | None = None,
) -> T:
    record = copy.deepcopy(record)
    if child_id is None:
        child_id = f"gen{generation}_child_{index:03d}"
    record.update(
        individual_id=child_id,
        generation=generation,
        parent_ids=list(dict.fromkeys(parents)),
        source_metadata=None,
        user_rating=None,
    )
    record["phenotype_metrics"] = {
        "lufs_normalized": None,
        "lufs_target": -14.0,
        "feature_vector_12d": [],
    }
    for k in ("fitness", "predicted_rating", "fitness_components"):
        record.pop(k, None)
    refresh_features(record)
    validate_record(record)
    return record


def signature(record: MusicData) -> str:
    return json.dumps(record["genotype"], sort_keys=True, separators=(",", ":"))


def _validate_songs(songs: list[MusicData]) -> None:
    if len(songs) < 2:
        raise ValueError("At least two rated songs required")
    identifiers = set()
    for song in songs:
        validate_record(song, seed=True)
        identifiers.add(song["individual_id"])
    if len(identifiers) != len(songs):
        raise ValueError("Duplicate IDs")


def _fitness_value(individual: _MusicIndividual) -> float:
    return cast(float, individual.fitness.values[0])


def _best_novel(
    final: list[_MusicIndividual], songs: list[MusicData]
) -> _MusicIndividual:
    candidates = []
    for individual in final:
        if individual["generation"] <= 0:
            continue
        is_seed = False
        for song in songs:
            if individual["genotype"] == song["genotype"]:
                is_seed = True
                break
        if is_seed:
            continue
        candidates.append(individual)
    if not candidates:
        raise ValueError(
            "No novel child in final population; increase variation or population"
        )
    return max(candidates, key=_fitness_value)


def evolve_music(
    songs: list[MusicData],
    fitness: Callable[[MusicData], float] | None = None,
    *,
    config: GAConfig = MUSIC_DEFAULT_CONFIG,
    details: bool = False,
) -> tuple[MusicData, Any] | tuple[MusicData, Any, MusicData]:
    _validate_songs(songs)
    evaluator = MusicEvaluator(songs) if fitness is None else fitness
    lineage: list[MusicData] = []
    used_ids = set()
    for song in songs:
        used_ids.add(song["individual_id"])

    def create_offspring(
        parent: _MusicIndividual, generation: int, index: int
    ) -> _MusicIndividual:
        base_id = f"gen{generation}_child_{index:03d}"
        child_id = base_id
        suffix = 1
        while child_id in used_ids:
            child_id = f"{base_id}_{suffix}"
            suffix += 1
        used_ids.add(child_id)
        child = make_child(
            parent, generation, index, [parent["individual_id"]], child_id=child_id
        )
        lineage.append(
            {
                "individual_id": child["individual_id"],
                "generation": generation,
                "parent_ids": child["parent_ids"],
            }
        )
        return child

    def cross_parents(
        left: _MusicIndividual, right: _MusicIndividual
    ) -> tuple[_MusicIndividual, _MusicIndividual]:
        parents = list(dict.fromkeys(left["parent_ids"] + right["parent_ids"]))
        crossover(left, right)
        left["parent_ids"][:] = parents
        right["parent_ids"][:] = parents
        return left, right

    def score(individual: _MusicIndividual) -> tuple[float]:
        return (evaluate_music(individual, evaluator),)

    population = []
    for song in songs:
        population.append(_MusicIndividual(song))
    final, history = evolve(
        population,
        fitness_function=score,
        crossover=cross_parents,
        mutation=mutate_music,
        config=config,
        offspring_factory=create_offspring,
    )
    best_individual = _best_novel(final, songs)
    best = copy.deepcopy(dict(best_individual))
    validate_record(best)
    diagnostics = getattr(getattr(evaluator, "model", None), "diagnostics", {})
    if details:
        return (
            best,
            history,
            {
                "preference_validation": diagnostics,
                "lineage": lineage,
                "final_population": final,
                "best_overall": max(final, key=_fitness_value),
            },
        )
    return best, history
