"""Section-boundary crossover for four-block symbolic genotypes."""

import copy
from collections.abc import Sequence
from typing import Any

from evo_music.music.genotype import validate_genotype


def _section_boundaries(genotype: dict[str, Any]) -> tuple[int, ...]:
    sections = genotype.get("sections")
    forms = {"AABA": ("A", "A", "B", "A"), "ABAB": ("A", "B", "A", "B"), "AA'BA": ("A", "A'", "B", "A")}
    labels = forms[genotype["block_a"]["form_pattern"]]
    bars = genotype["block_b"]["bars"]
    if not isinstance(sections, list) or len(sections) != len(labels):
        raise ValueError("sections must describe each occurrence in the form pattern")
    boundaries = []
    start = 0
    for section, label in zip(sections, labels):
        if not isinstance(section, dict) or section.get("label") != label:
            raise ValueError("section labels must match the form pattern")
        left, right = section.get("start_bar"), section.get("end_bar")
        if (
            isinstance(left, bool)
            or isinstance(right, bool)
            or not isinstance(left, int)
            or not isinstance(right, int)
            or left != start
            or not left < right <= len(bars)
        ):
            raise ValueError("section ranges must be contiguous, nonempty, and within the bars")
        start = right
        boundaries.append(right)
    if start != len(bars):
        raise ValueError("section ranges must cover all bars")
    return tuple(boundaries[:-1])


def crossover_sections(
    left: dict[str, Any], right: dict[str, Any], *, cuts: Sequence[int]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Swap complete bar-level harmony segments at explicit section boundaries.

    Each section uses a zero-based, half-open ``[start_bar, end_bar)`` range.
    Parents must share a section layout, key, mode and cadence type. This helper
    preserves the other blocks and does not prove tonal or cadence validity.
    """
    validate_genotype(left)
    validate_genotype(right)
    left_boundaries = _section_boundaries(left)
    right_boundaries = _section_boundaries(right)
    compatible = (
        left["sections"] == right["sections"]
        and left["block_a"]["form_pattern"] == right["block_a"]["form_pattern"]
        and left["block_a"]["pitch_class"] == right["block_a"]["pitch_class"]
        and left["block_a"]["mode"] == right["block_a"]["mode"]
        and left["block_b"]["cadence_type"] == right["block_b"]["cadence_type"]
    )
    if not compatible or left_boundaries != right_boundaries:
        raise ValueError("parents must have compatible sections, key, mode and cadence type")
    if (
        not cuts
        or any(isinstance(cut, bool) or not isinstance(cut, int) or cut not in left_boundaries for cut in cuts)
        or len(set(cuts)) != len(cuts)
        or list(cuts) != sorted(cuts)
    ):
        raise ValueError("cuts must be strictly increasing interior section boundaries")
    child_left, child_right = copy.deepcopy(left), copy.deepcopy(right)
    bars_left, bars_right = child_left["block_b"]["bars"], child_right["block_b"]["bars"]
    for index in range(0, len(cuts), 2):
        start = cuts[index]
        end = cuts[index + 1] if index + 1 < len(cuts) else len(bars_left)
        bars_left[start:end], bars_right[start:end] = bars_right[start:end], bars_left[start:end]
    return child_left, child_right
