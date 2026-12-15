import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from music.arrangements import load_genotypes
from music.helper import validate_genotype
from music.steps import crossover_sections


def genotype(degree, grid):
    sections = []
    for label, start, end in [("A", 0, 2), ("A'", 2, 3), ("B", 3, 6), ("A", 6, 7)]:
        sections.append({"label": label, "start_bar": start, "end_bar": end})
    bars = []
    for _ in range(7):
        bars.append({"degree": degree, "quality": "m", "ext": "7"})
    return {
        "block_a": {
            "pitch_class": 0,
            "mode": 0,
            "bpm_q": 65,
            "form_pattern": "AA'BA",
            "register_band": "B",
            "dyn_arc": [0, 127],
        },
        "block_b": {"bars": bars, "cadence_type": "authentic_V_I_or_V_i"},
        "block_c": {
            "n_grid": grid,
            "k_mel": 2,
            "k_bass": grid - 1,
            "rot_mel": grid - 1,
            "rot_bass": 0,
        },
        "block_d": {
            "contour_vector": [[-2, 0, 2]],
            "interval_var_target": 0,
            "chord_tone_bias": 0.5,
            "timbre_patch": 127,
        },
        "sections": sections,
    }


class MusicReorganizationContractTests(unittest.TestCase):
    def test_loader_and_helper_reject_invalid_second_record_without_writing(self):
        valid = genotype("I", 8)
        invalid = copy.deepcopy(valid)
        invalid["block_c"]["rot_mel"] = 8
        error = r"^rot_mel must be an integer in \[0, 7\]$"
        with self.assertRaisesRegex(ValueError, error):
            validate_genotype(invalid)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "genotypes.json"
            path.write_text(json.dumps([valid, invalid]), encoding="utf-8")
            before = hashlib.sha256(path.read_bytes()).digest()
            with self.assertRaisesRegex(ValueError, error):
                load_genotypes(path)
            self.assertEqual(hashlib.sha256(path.read_bytes()).digest(), before)

    def test_uneven_section_crossover_keeps_each_parent_rhythm_block(self):
        left, right = genotype("I", 16), genotype("V", 8)
        before = copy.deepcopy((left, right))
        child, sibling = crossover_sections(left, right, cuts=[2, 3, 6])
        degrees = []
        for chord in child["block_b"]["bars"]:
            degrees.append(chord["degree"])
        self.assertEqual(degrees, list("IIVIIIV"))
        self.assertEqual(child["block_c"], left["block_c"])
        self.assertEqual(sibling["block_c"], right["block_c"])
        self.assertEqual((left, right), before)
        for cuts in ([1], [True], [2, 2], [6, 2]):
            with (
                self.subTest(cuts=cuts),
                self.assertRaisesRegex(
                    ValueError,
                    "^cuts must be strictly increasing interior section boundaries$",
                ),
            ):
                crossover_sections(left, right, cuts=cuts)

    def test_deleted_music_modules_do_not_return_as_compatibility_shims(self):
        for name in (
            "arrangement",
            "genotype",
            "genotype_crossover",
            "operators",
            "seeds",
        ):
            with self.subTest(name=name):
                self.assertIsNone(importlib.util.find_spec("music." + name))
