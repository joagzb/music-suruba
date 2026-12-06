"""Musical operators for note-level seed chromosomes."""

import bisect
import random
from fractions import Fraction
from typing import Any

from evo_music import DataContraints as limits

def _boundaries(durations: list[float]) -> dict[Fraction, int]:
    total = Fraction()
    boundaries = {}
    for index, value in enumerate(durations):
        total += Fraction(str(value))
        boundaries[total] = index + 1
    return boundaries


def crossover(left: dict[str, Any], right: dict[str, Any], *, rng: Any = random) -> tuple:
    """Swap suffixes at a shared note and chord boundary in compatible seeds.

    Mutates both inputs in place and returns them in DEAP operator form. If no
    compatible interior boundary exists, the inputs are returned unchanged.
    """
    keys = ("time_signature", "key_root_pc", "mode", "quantization_step")
    if any(left["metadata"][key] != right["metadata"][key] for key in keys):
        return left, right
    a, b = left["genes"], right["genes"]
    notes_a = _boundaries(a["rhythm_beats"])
    notes_b = _boundaries(b["rhythm_beats"])
    chords_a = _boundaries([chord["duration_beats"] for chord in a["harmony_chords"]])
    chords_b = _boundaries([chord["duration_beats"] for chord in b["harmony_chords"]])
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


def mutate_pitch(individual: dict[str, Any], *, rng: Any = random) -> tuple:
    """Move one melody note to an adjacent scale pitch, retaining timing."""
    metadata = individual["metadata"]
    scales = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10)}
    if metadata["mode"] not in scales:
        raise ValueError("pitch mutation supports major and minor modes")
    pitch_classes = {(metadata["key_root_pc"] + degree) % 12 for degree in scales[metadata["mode"]]}
    allowed = [pitch for pitch in range(limits.MIDI_MIN, limits.MIDI_MAX + 1) if pitch % 12 in pitch_classes]
    melody = individual["genes"]["melody_midi"]
    index = rng.randrange(len(melody))
    position = bisect.bisect_left(allowed, melody[index])
    choices = [allowed[pos] for pos in (position - 1, position, position + 1)
               if 0 <= pos < len(allowed) and allowed[pos] != melody[index]]
    melody[index] = rng.choice(choices)
    return (individual,)
