from dataclasses import dataclass

import DataContraints


@dataclass(frozen=True)
class GAConfig:
    """Run settings shared by the generic engine and its adapters."""

    generations: int = DataContraints.DEFAULT_GENERATIONS
    crossover_probability: float = DataContraints.DEFAULT_CROSSOVER_PROBABILITY
    mutation_probability: float = DataContraints.DEFAULT_MUTATION_PROBABILITY
    elite_count: int = DataContraints.DEFAULT_ELITE_COUNT
    max_elite_generations: int = DataContraints.DEFAULT_MAX_ELITE_GENERATIONS

    def __post_init__(self) -> None:
        if not isinstance(self.generations, int) or self.generations < 0:
            raise ValueError("generations must be a non-negative integer")
        if not isinstance(self.elite_count, int) or self.elite_count < 0:
            raise ValueError("elite_count must be between zero and population size")

        for probability in (self.crossover_probability, self.mutation_probability):
            if not 0 <= probability <= 1:
                raise ValueError("variation probabilities must be between zero and one")

        # Unlike the legacy generation and elite counts, this limit rejects bool.
        if isinstance(self.max_elite_generations, bool):
            raise ValueError("max_elite_generations must be a positive integer")  # noqa: TRY004
        if not isinstance(self.max_elite_generations, int) or self.max_elite_generations < 1:
            raise ValueError("max_elite_generations must be a positive integer")


DEFAULT_GA_CONFIG = GAConfig()
MUSIC_DEFAULT_CONFIG = GAConfig(
    generations=DataContraints.MUSIC_DEFAULT_GENERATIONS, elite_count=DataContraints.MUSIC_DEFAULT_ELITE_COUNT
)
