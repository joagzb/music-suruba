import unittest

from evo_music.evolution.micro_config import MicroGAConfig


class MicroGAConfigTests(unittest.TestCase):
    def test_accepts_boundaries(self):
        self.assertEqual(MicroGAConfig(gene_count=100, crossover_probability=0.70,
                                       mutation_probability=0.01, elite_count=1).population_size, 30)
        MicroGAConfig(gene_count=100, crossover_probability=0.85,
                      mutation_probability=0.1, elite_count=2)

    def test_rejects_out_of_range_parameters(self):
        base = dict(gene_count=100, crossover_probability=0.8, mutation_probability=0.05, elite_count=1)
        for field, value in (("gene_count", 0), ("population_size", 29), ("elite_count", 3),
                             ("crossover_probability", 0.69), ("mutation_probability", 0.009),
                             ("mutation_probability", 0.101)):
            data = dict(base, **{field: value})
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                MicroGAConfig(**data)


if __name__ == "__main__":
    unittest.main()
