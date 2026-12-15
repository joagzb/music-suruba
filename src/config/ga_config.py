"""Configuration for the generic genetic algorithm."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GAConfig:
    generations: int = 1
    crossover_probability: float = 0.8
    mutation_probability: float = 0.05
    elite_count: int = 0
    max_elite_generations: int = 3

    def __post_init__(self) -> None:
        if not isinstance(self.generations, int):
            raise ValueError("generations must be a non-negative integer")
        if self.generations < 0:
            raise ValueError("generations must be a non-negative integer")
        if not isinstance(self.elite_count, int):
            raise ValueError("elite_count must be between zero and population size")
        if self.elite_count < 0:
            raise ValueError("elite_count must be between zero and population size")
        if not 0 <= self.crossover_probability <= 1:
            raise ValueError("variation probabilities must be between zero and one")
        if not 0 <= self.mutation_probability <= 1:
            raise ValueError("variation probabilities must be between zero and one")
        if isinstance(self.max_elite_generations, bool):
            raise ValueError("max_elite_generations must be a positive integer")
        if not isinstance(self.max_elite_generations, int):
            raise ValueError("max_elite_generations must be a positive integer")
        if self.max_elite_generations < 1:
            raise ValueError("max_elite_generations must be a positive integer")


DEFAULT_GA_CONFIG = GAConfig()
MUSIC_DEFAULT_CONFIG = GAConfig(generations=10, elite_count=2)
DEMO_CONFIG = GAConfig(
    generations=20, crossover_probability=0.8, mutation_probability=0.2, elite_count=1
)
