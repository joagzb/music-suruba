"""Validate the symbolic four-block music genotype."""

import json
import math
from pathlib import Path
from typing import Any


def _integer(value: Any, name: str, low: int, high: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")


def _choice(value: Any, name: str, choices: tuple) -> None:
    if value not in choices:
        raise ValueError(f"invalid {name}")


def _number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return value


def validate_genotype(genotype: dict[str, Any]) -> None:
    """Validate the specified domains of a JSON-compatible four-block genotype.

    ``dyn_arc`` is represented here as a nonempty array of MIDI velocities;
    ``rot_mel`` and ``rot_bass`` rotate the two rhythmic generators separately.
    Quantization steps for bias and interval variance are not specified yet.
    """
    if not isinstance(genotype, dict):
        raise ValueError("genotype must be an object")
    try:
        a, b, c, d = (genotype[key] for key in ("block_a", "block_b", "block_c", "block_d"))
        if not all(isinstance(block, dict) for block in (a, b, c, d)):
            raise ValueError("all four blocks must be objects")
        _integer(a["pitch_class"], "pitch_class", 0, 11)
        _integer(a["mode"], "mode", 0, 1)
        _integer(a["bpm_q"], "bpm_q", 65, 165)
        _choice(a["form_pattern"], "form_pattern", ("AABA", "ABAB", "AA'BA"))
        _choice(a["register_band"], "register_band", ("B", "M", "A"))
        if not isinstance(a["dyn_arc"], list) or not a["dyn_arc"]:
            raise ValueError("dyn_arc must be a nonempty array")
        for velocity in a["dyn_arc"]:
            _integer(velocity, "dyn_arc velocity", 0, 127)
        bars = b["bars"]
        if not isinstance(bars, list) or not bars:
            raise ValueError("bars must be a nonempty array")
        for chord in bars:
            if not isinstance(chord, dict):
                raise ValueError("each chord must be an object")
            _choice(chord["degree"], "degree", ("I", "II", "III", "IV", "V", "VI", "VII"))
            _choice(chord["quality"], "quality", ("M", "m", "dim"))
            _choice(chord["ext"], "ext", ("none", "7"))
        _choice(b["cadence_type"], "cadence_type", ("authentic_V_I_or_V_i", "deceptive_V_vi"))
        grid = c["n_grid"]
        _integer(grid, "n_grid", 8, 16)
        _choice(grid, "n_grid", (8, 12, 16))
        for key in ("k_mel", "k_bass"):
            _integer(c[key], key, 2, grid - 1)
        for key in ("rot_mel", "rot_bass"):
            _integer(c[key], key, 0, grid - 1)
        contours = d["contour_vector"]
        if not isinstance(contours, list) or not contours:
            raise ValueError("contour_vector must contain phrases")
        for phrase in contours:
            if not isinstance(phrase, list) or not phrase:
                raise ValueError("each contour phrase must be a nonempty array")
            for direction in phrase:
                _integer(direction, "contour direction", -2, 2)
        if _number(d["interval_var_target"], "interval_var_target") < 0:
            raise ValueError("interval_var_target must be nonnegative")
        if not 0.5 <= _number(d["chord_tone_bias"], "chord_tone_bias") <= 0.9:
            raise ValueError("chord_tone_bias must be in [0.5, 0.9]")
        _integer(d["timbre_patch"], "timbre_patch", 0, 127)
    except KeyError as error:
        raise ValueError(f"missing genotype field: {error.args[0]}") from error


def load_genotypes(path: str | Path) -> list[dict[str, Any]]:
    """Load a nonempty JSON array of validated four-block genotypes."""
    with open(path, encoding="utf-8") as source:
        values = json.load(source)
    if not isinstance(values, list) or not values:
        raise ValueError("genotype file must contain a nonempty array")
    for value in values:
        validate_genotype(value)
    return values
