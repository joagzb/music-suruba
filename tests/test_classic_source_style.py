import ast
import unittest
from pathlib import Path


class ClassicSourceStyleTests(unittest.TestCase):
    def test_project_code_has_no_comprehensions_generator_expressions_or_lambdas(self):
        project_root = Path(__file__).resolve().parents[1]
        compact_nodes = (
            ast.ListComp,
            ast.SetComp,
            ast.DictComp,
            ast.GeneratorExp,
            ast.Lambda,
        )
        findings = []
        for directory in ("src", "tests"):
            source_root = project_root / directory
            for path in source_root.rglob("*.py"):
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                for node in ast.walk(tree):
                    if isinstance(node, compact_nodes):
                        findings.append(
                            f"{path.relative_to(project_root)}:{node.lineno}"
                        )
        self.assertEqual(findings, [])

    def test_project_code_has_no_long_boolean_chains_in_if_statements(self):
        project_root = Path(__file__).resolve().parents[1]
        findings = []
        for directory in ("src", "tests"):
            source_root = project_root / directory
            for path in source_root.rglob("*.py"):
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
                for node in ast.walk(tree):
                    if not isinstance(node, ast.If):
                        continue
                    if not isinstance(node.test, ast.BoolOp):
                        continue
                    if len(node.test.values) >= 3:
                        findings.append(
                            f"{path.relative_to(project_root)}:{node.lineno}"
                        )
        self.assertEqual(findings, [])
