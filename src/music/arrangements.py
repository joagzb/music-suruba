"""Prepare symbolic music arrangements for evolution."""

import copy
import json
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

import DataContraints as limits
from music.helper import validate_genotype


def _number(value: Any, name: str) -> Fraction:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number")  # noqa: TRY004
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")  # noqa: TRY004
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError(f"{name} must be finite") from error


def _integer(value: Any, name: str, minimum: int, maximum: int) -> None:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer between {minimum} and {maximum}")
    if not isinstance(value, int):
        raise ValueError(f"{name} must be an integer between {minimum} and {maximum}")
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be an integer between {minimum} and {maximum}")


def _text(value: Any, name: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a nonempty string")
    if not value.strip():
        raise ValueError(f"{name} must be a nonempty string")


def _validate_seed(seed: Any) -> None:
    if not isinstance(seed, dict):
        raise ValueError("each seed must be an object")  # noqa: TRY004
    try:
        if seed["schema_version"] != "1.0":
            raise ValueError("unsupported schema_version")
        _text(seed["chromosome_id"], "chromosome_id")
        metadata, genes = seed["metadata"], seed["genes"]
        if not isinstance(metadata, dict):
            raise ValueError("metadata and genes must be objects")  # noqa: TRY004
        if not isinstance(genes, dict):
            raise ValueError("metadata and genes must be objects")  # noqa: TRY004
        _text(metadata["role"], "role")
        _text(metadata["mode"], "mode")
        _integer(metadata["key_root_pc"], "key_root_pc", limits.PITCH_CLASS_MIN, limits.PITCH_CLASS_MAX)
        if _number(metadata["tempo_bpm"], "tempo_bpm") <= 0:
            raise ValueError("tempo_bpm must be positive")
        step = _number(metadata["quantization_step"], "quantization_step")
        if step <= 0:
            raise ValueError("quantization_step must be positive")
        signature = metadata["time_signature"]
        if not isinstance(signature, list):
            raise ValueError("time_signature must have two integers")
        if len(signature) != 2:
            raise ValueError("time_signature must have two integers")
        numerator, denominator = signature
        _integer(numerator, "time signature numerator", 1, 128)
        _integer(denominator, "time signature denominator", 1, 128)
        if denominator & (denominator - 1):
            raise ValueError("time signature denominator must be a power of two")
        melody = genes["melody_midi"]
        rhythm = genes["rhythm_beats"]
        velocities = genes["dynamics_velocity"]
        for events in (melody, rhythm, velocities):
            if not isinstance(events, list):
                raise ValueError("melody, rhythm and velocities must be arrays")
        if not melody:
            raise ValueError("event arrays must be nonempty and have equal lengths")
        if len(melody) != len(rhythm):
            raise ValueError("event arrays must be nonempty and have equal lengths")
        if len(melody) != len(velocities):
            raise ValueError("event arrays must be nonempty and have equal lengths")
        for value in melody:
            _integer(value, "MIDI pitch", limits.MIDI_MIN, limits.MIDI_MAX)
        for value in velocities:
            _integer(value, "MIDI velocity", limits.MIDI_MIN, limits.MIDI_MAX)
        _integer(genes["timbre_gm_program"], "GM program", limits.MIDI_MIN, limits.MIDI_MAX)

        def duration(value: Any) -> Fraction:
            result = _number(value, "duration")
            if result <= 0:
                raise ValueError("durations must be positive multiples of quantization_step")
            if (result / step).denominator != 1:
                raise ValueError("durations must be positive multiples of quantization_step")
            return result

        rhythm_total = Fraction()
        for value in rhythm:
            rhythm_total += duration(value)
        chords = genes["harmony_chords"]
        if not isinstance(chords, list):
            raise ValueError("harmony_chords must be a nonempty array")
        if not chords:
            raise ValueError("harmony_chords must be a nonempty array")
        chord_total = Fraction()
        for chord in chords:
            if not isinstance(chord, dict):
                raise ValueError("each chord must be an object")  # noqa: TRY004
            _integer(chord["root_pc"], "chord root_pc", limits.PITCH_CLASS_MIN, limits.PITCH_CLASS_MAX)
            _text(chord["quality"], "chord quality")
            chord_total += duration(chord["duration_beats"])
        measure = Fraction(numerator * 4, denominator)
        if chord_total != rhythm_total:
            raise ValueError("rhythm and harmony must span the same whole number of measures")
        if (rhythm_total / measure).denominator != 1:
            raise ValueError("rhythm and harmony must span the same whole number of measures")
    except KeyError as error:
        raise ValueError(f"missing seed field: {error.args[0]}") from error


def load_seeds(path: str | Path) -> list[dict[str, Any]]:
    """Load a JSON array of validated musical seed chromosomes."""
    with open(path, encoding="utf-8") as source:
        seeds = json.load(source)
    if not isinstance(seeds, list):
        raise ValueError("seed file must contain a nonempty array")
    if not seeds:
        raise ValueError("seed file must contain a nonempty array")
    for seed in seeds:
        _validate_seed(seed)
    return seeds


def load_genotypes(path: str | Path) -> list[dict[str, Any]]:
    """Load a nonempty JSON array of validated four-block genotypes."""
    with open(path, encoding="utf-8") as source:
        values = json.load(source)
    if not isinstance(values, list):
        raise ValueError("genotype file must contain a nonempty array")
    if not values:
        raise ValueError("genotype file must contain a nonempty array")
    for value in values:
        validate_genotype(value)
    return values


def assemble_sections(sections: Sequence[dict[str, Any]], *, chromosome_id: str) -> dict[str, Any]:
    """Concatenate compatible legacy note-level sections without mutating them."""
    if not sections:
        raise ValueError("sections must not be empty")
    if not isinstance(chromosome_id, str):
        raise ValueError("chromosome_id must be a nonempty string")
    if not chromosome_id.strip():
        raise ValueError("chromosome_id must be a nonempty string")
    first = sections[0]
    metadata_keys = ("tempo_bpm", "time_signature", "key_root_pc", "mode", "quantization_step")
    for section in sections[1:]:
        for key in metadata_keys:
            if section["metadata"][key] != first["metadata"][key]:
                raise ValueError("sections must have matching tempo, meter, key, mode and quantization")
        if section["genes"]["timbre_gm_program"] != first["genes"]["timbre_gm_program"]:
            raise ValueError("sections must use the same GM program")
    song = copy.deepcopy(first)
    song["chromosome_id"] = chromosome_id
    song["metadata"]["role"] = "song"
    for section in sections[1:]:
        for key in ("melody_midi", "rhythm_beats", "harmony_chords", "dynamics_velocity"):
            song["genes"][key].extend(copy.deepcopy(section["genes"][key]))
    return song
