"""Implemented four-block music steps; other music steps remain unfinished."""

import bisect
import copy
import random
from collections.abc import Sequence
from fractions import Fraction
from typing import Any

import DataContraints as limits
from music.helper import validate_genotype


def _section_boundaries(genotype: dict[str, Any]) -> tuple[int, ...]:
    sections = genotype.get("sections")
    forms = {"AABA": ("A", "A", "B", "A"), "ABAB": ("A", "B", "A", "B"), "AA'BA": ("A", "A'", "B", "A")}
    labels = forms[genotype["block_a"]["form_pattern"]]
    bars = genotype["block_b"]["bars"]
    if not isinstance(sections, list):
        raise ValueError("sections must describe each occurrence in the form pattern")
    if len(sections) != len(labels):
        raise ValueError("sections must describe each occurrence in the form pattern")
    boundaries = []
    start = 0
    for section, label in zip(sections, labels):
        if not isinstance(section, dict):
            raise ValueError("section labels must match the form pattern")
        if section.get("label") != label:
            raise ValueError("section labels must match the form pattern")
        left, right = section.get("start_bar"), section.get("end_bar")
        if isinstance(left, bool):
            raise ValueError("section ranges must be contiguous, nonempty, and within the bars")
        if isinstance(right, bool):
            raise ValueError("section ranges must be contiguous, nonempty, and within the bars")
        if not isinstance(left, int):
            raise ValueError("section ranges must be contiguous, nonempty, and within the bars")
        if not isinstance(right, int):
            raise ValueError("section ranges must be contiguous, nonempty, and within the bars")
        if left != start:
            raise ValueError("section ranges must be contiguous, nonempty, and within the bars")
        if not left < right <= len(bars):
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
    error_message = "parents must have compatible sections, key, mode and cadence type"
    if left["sections"] != right["sections"]:
        raise ValueError(error_message)
    if left["block_a"]["form_pattern"] != right["block_a"]["form_pattern"]:
        raise ValueError(error_message)
    if left["block_a"]["pitch_class"] != right["block_a"]["pitch_class"]:
        raise ValueError(error_message)
    if left["block_a"]["mode"] != right["block_a"]["mode"]:
        raise ValueError(error_message)
    if left["block_b"]["cadence_type"] != right["block_b"]["cadence_type"]:
        raise ValueError(error_message)
    if left_boundaries != right_boundaries:
        raise ValueError("parents must have compatible sections, key, mode and cadence type")
    if not cuts:
        raise ValueError("cuts must be strictly increasing interior section boundaries")
    for cut in cuts:
        if isinstance(cut, bool):
            raise ValueError("cuts must be strictly increasing interior section boundaries")
        if not isinstance(cut, int):
            raise ValueError("cuts must be strictly increasing interior section boundaries")
        if cut not in left_boundaries:
            raise ValueError("cuts must be strictly increasing interior section boundaries")
    if len(set(cuts)) != len(cuts):
        raise ValueError("cuts must be strictly increasing interior section boundaries")
    if list(cuts) != sorted(cuts):
        raise ValueError("cuts must be strictly increasing interior section boundaries")
    child_left, child_right = copy.deepcopy(left), copy.deepcopy(right)
    bars_left, bars_right = child_left["block_b"]["bars"], child_right["block_b"]["bars"]
    for index in range(0, len(cuts), 2):
        start = cuts[index]
        if index + 1 < len(cuts):
            end = cuts[index + 1]
        else:
            end = len(bars_left)
        bars_left[start:end], bars_right[start:end] = bars_right[start:end], bars_left[start:end]
    return child_left, child_right


def _boundaries(durations: list[float]) -> dict[Fraction, int]:
    total = Fraction()
    boundaries = {}
    for index, value in enumerate(durations):
        total += Fraction(str(value))
        boundaries[total] = index + 1
    return boundaries


def crossover(
    left: dict[str, Any], right: dict[str, Any], *, rng: Any = random
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Swap suffixes at a shared note and chord boundary in compatible seeds.

    Mutates both inputs in place and returns them in DEAP operator form. If no
    compatible interior boundary exists, the inputs are returned unchanged.
    """
    keys = ("time_signature", "key_root_pc", "mode", "quantization_step")
    for key in keys:
        if left["metadata"][key] != right["metadata"][key]:
            return left, right
    a, b = left["genes"], right["genes"]
    notes_a = _boundaries(a["rhythm_beats"])
    notes_b = _boundaries(b["rhythm_beats"])
    durations_a = []
    for chord in a["harmony_chords"]:
        durations_a.append(chord["duration_beats"])
    chords_a = _boundaries(durations_a)
    durations_b = []
    for chord in b["harmony_chords"]:
        durations_b.append(chord["duration_beats"])
    chords_b = _boundaries(durations_b)
    end = max(notes_a)
    if end != max(notes_b):
        return left, right
    common = sorted((notes_a.keys() & notes_b.keys() & chords_a.keys() & chords_b.keys()) - {end})
    if not common:
        return left, right
    cut = rng.choice(common)
    for key in ("melody_midi", "rhythm_beats", "dynamics_velocity"):
        i, j = notes_a[cut], notes_b[cut]
        a[key][i:], b[key][j:] = b[key][j:], a[key][i:]
    i, j = chords_a[cut], chords_b[cut]
    a["harmony_chords"][i:], b["harmony_chords"][j:] = b["harmony_chords"][j:], a["harmony_chords"][i:]
    return left, right


def mutate_pitch(individual: dict[str, Any], *, rng: Any = random) -> tuple[dict[str, Any]]:
    """Move one melody note to an adjacent scale pitch, retaining timing."""
    metadata = individual["metadata"]
    scales = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10)}
    if metadata["mode"] not in scales:
        raise ValueError("pitch mutation supports major and minor modes")
    pitch_classes = set()
    for degree in scales[metadata["mode"]]:
        pitch_class = (metadata["key_root_pc"] + degree) % 12
        pitch_classes.add(pitch_class)
    allowed = []
    for pitch in range(limits.MIDI_MIN, limits.MIDI_MAX + 1):
        if pitch % 12 in pitch_classes:
            allowed.append(pitch)
    melody = individual["genes"]["melody_midi"]
    index = rng.randrange(len(melody))
    position = bisect.bisect_left(allowed, melody[index])
    choices = []
    for pos in (position - 1, position, position + 1):
        if 0 <= pos < len(allowed):
            if allowed[pos] != melody[index]:
                choices.append(allowed[pos])
    melody[index] = rng.choice(choices)
    return (individual,)
