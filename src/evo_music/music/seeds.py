"""Read and validate symbolic musical seed chromosomes."""

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from evo_music import DataContraints as limits

def _number(value: Any, name: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError(f"{name} must be finite") from error


def _integer(value: Any, name: str, minimum: int, maximum: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be an integer between {minimum} and {maximum}")


def _text(value: Any, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")


def _validate_seed(seed: Any) -> None:
    if not isinstance(seed, dict):
        raise ValueError("each seed must be an object")
    try:
        if seed["schema_version"] != "1.0":
            raise ValueError("unsupported schema_version")
        _text(seed["chromosome_id"], "chromosome_id")
        metadata, genes = seed["metadata"], seed["genes"]
        if not isinstance(metadata, dict) or not isinstance(genes, dict):
            raise ValueError("metadata and genes must be objects")
        _text(metadata["role"], "role")
        _text(metadata["mode"], "mode")
        _integer(metadata["key_root_pc"], "key_root_pc", limits.PITCH_CLASS_MIN, limits.PITCH_CLASS_MAX)
        if _number(metadata["tempo_bpm"], "tempo_bpm") <= 0:
            raise ValueError("tempo_bpm must be positive")
        step = _number(metadata["quantization_step"], "quantization_step")
        if step <= 0:
            raise ValueError("quantization_step must be positive")
        signature = metadata["time_signature"]
        if not isinstance(signature, list) or len(signature) != 2:
            raise ValueError("time_signature must have two integers")
        numerator, denominator = signature
        _integer(numerator, "time signature numerator", 1, 128)
        _integer(denominator, "time signature denominator", 1, 128)
        if denominator & (denominator - 1):
            raise ValueError("time signature denominator must be a power of two")
        melody, rhythm, velocities = (genes[key] for key in ("melody_midi", "rhythm_beats", "dynamics_velocity"))
        if not all(isinstance(events, list) for events in (melody, rhythm, velocities)):
            raise ValueError("melody, rhythm and velocities must be arrays")
        if not melody or len(melody) != len(rhythm) or len(melody) != len(velocities):
            raise ValueError("event arrays must be nonempty and have equal lengths")
        for value in melody:
            _integer(value, "MIDI pitch", limits.MIDI_MIN, limits.MIDI_MAX)
        for value in velocities:
            _integer(value, "MIDI velocity", limits.MIDI_MIN, limits.MIDI_MAX)
        _integer(genes["timbre_gm_program"], "GM program", limits.MIDI_MIN, limits.MIDI_MAX)

        def duration(value: Any) -> Fraction:
            result = _number(value, "duration")
            if result <= 0 or (result / step).denominator != 1:
                raise ValueError("durations must be positive multiples of quantization_step")
            return result

        rhythm_total = sum((duration(value) for value in rhythm), Fraction())
        chords = genes["harmony_chords"]
        if not isinstance(chords, list) or not chords:
            raise ValueError("harmony_chords must be a nonempty array")
        chord_total = Fraction()
        for chord in chords:
            if not isinstance(chord, dict):
                raise ValueError("each chord must be an object")
            _integer(chord["root_pc"], "chord root_pc", limits.PITCH_CLASS_MIN, limits.PITCH_CLASS_MAX)
            _text(chord["quality"], "chord quality")
            chord_total += duration(chord["duration_beats"])
        measure = Fraction(numerator * 4, denominator)
        if chord_total != rhythm_total or (rhythm_total / measure).denominator != 1:
            raise ValueError("rhythm and harmony must span the same whole number of measures")
    except KeyError as error:
        raise ValueError(f"missing seed field: {error.args[0]}") from error


def load_seeds(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSON array of validated musical seed chromosomes."""
    with open(path, encoding="utf-8") as source:
        seeds = json.load(source)
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("seed file must contain a nonempty array")
    for seed in seeds:
        _validate_seed(seed)
    return seeds
