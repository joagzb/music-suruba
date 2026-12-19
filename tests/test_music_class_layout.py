import ast
import unittest
from pathlib import Path

from music import musicGA, steps


class MusicClassLayoutTests(unittest.TestCase):
    def test_music_production_classes_are_defined_only_in_types_files(self):
        source = Path(__file__).resolve().parents[1] / "src" / "music"
        misplaced = []
        for path in source.rglob("*.py"):
            if path.name == "types.py":
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    misplaced.append(f"{path.relative_to(source)}:{node.lineno}")  # noqa: PERF401
        self.assertEqual(misplaced, [])

    def test_crossover_is_in_music_steps(self):
        self.assertTrue(callable(steps.apply_crossover))

    def test_music_adapter_has_no_fitness_wrapper(self):
        self.assertFalse(hasattr(musicGA, "_evaluate_individual_fitness"))
