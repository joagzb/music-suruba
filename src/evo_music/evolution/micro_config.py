"""Configuration validation for the requested micro-GA."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class MicroGAConfig:
    """Validated micro-GA probabilities; mutation probability is per gene."""

    gene_count: int
    crossover_probability: float
    mutation_probability: float
    elite_count: int
    population_size: int = 30

    def __post_init__(self) -> None:
        if isinstance(self.gene_count, bool) or not isinstance(self.gene_count, int) or self.gene_count < 1:
            raise ValueError("gene_count must be a positive integer")
        if isinstance(self.population_size, bool) or self.population_size != 30 or not isinstance(self.population_size, int):
            raise ValueError("population_size must be 30")
        if isinstance(self.elite_count, bool) or not isinstance(self.elite_count, int) or self.elite_count not in (1, 2):
            raise ValueError("elite_count must be 1 or 2")
        for value in (self.crossover_probability, self.mutation_probability):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError("probabilities must be finite numbers")
        if not 0.70 <= self.crossover_probability <= 0.85:
            raise ValueError("crossover_probability must be in [0.70, 0.85]")
        if not 1 / self.gene_count <= self.mutation_probability <= 1 / math.sqrt(self.gene_count):
            raise ValueError("mutation_probability must be in [1/L, 1/sqrt(L)]")
