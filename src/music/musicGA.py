import copy
import math
from collections.abc import Callable, Sequence
from typing import Any

from deap import base, tools

from config.ga_config import MUSIC_DEFAULT_CONFIG, GAConfig
from GA.ga import evolve
from music.steps import crossover, mutate_pitch


class _Fitness(base.Fitness):  # type: ignore[misc]  # DEAP does not provide type information.
    weights = (1.0,)

    def __init__(self) -> None:
        super().__init__()
        self.original_score = 0.0

    def __lt__(self, other: Any) -> bool:
        return bool(self.original_score < other.original_score)

    def __le__(self, other: Any) -> bool:
        return bool(self.original_score <= other.original_score)

    def __deepcopy__(self, memo: dict[int, Any]) -> "_Fitness":
        result = _Fitness()
        result.wvalues = self.wvalues
        result.original_score = self.original_score
        return result


class _Individual(dict[str, Any]):
    def __init__(self, value: dict[str, Any]) -> None:
        super().__init__(copy.deepcopy(value))
        self.fitness = _Fitness()


def evolve_music(
    songs: Sequence[dict[str, Any]],
    fitness: Callable[[dict[str, Any]], float],
    *,
    config: GAConfig = MUSIC_DEFAULT_CONFIG,
) -> tuple[dict[str, Any], tools.Logbook]:
    """Evolve one section using validated seeds and a caller-supplied scorer.

    Seeds must all share a section role. The scorer returns a scalar to
    maximize. Scores are mapped monotonically to nonnegative roulette weights.
    This adapter does not yet implement tonal repair or fitness.
    """
    if not songs:
        raise ValueError("seeds must not be empty")
    roles = set()
    for seed in songs:
        roles.add(seed["metadata"]["role"])
    if len(roles) != 1:
        raise ValueError("all seeds must have the same section role")
    for seed in songs:
        if seed["metadata"]["mode"] not in ("major", "minor"):
            raise ValueError("evolution supports major and minor modes")

    population = []
    for index in range(len(population)):
        source_song = songs[index % len(songs)]
        population.append(_Individual(source_song))

    def evaluate(individual: _Individual) -> tuple[float]:
        score = fitness(individual)
        if not math.isfinite(score):
            raise ValueError("music fitness must be finite")
        individual.fitness.original_score = score
        if score < 0:
            return (1.0 / (1.0 - score),)
        return (1.0 + score,)

    final, history = evolve(
        population,
        fitness_function=evaluate,
        crossover=crossover,
        mutation=mutate_pitch,
        config=config,
    )
    return dict(tools.selBest(final, 1)[0]), history
