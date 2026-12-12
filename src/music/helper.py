"""Validate symbolic music data."""

import math
from typing import Any

import DataContraints as limits


def _integer(value: Any, name: str, low: int, high: int) -> None:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")
    if not isinstance(value, int):
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")
    if not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")


def _choice(value: Any, name: str, choices: tuple[Any, ...]) -> None:
    if value not in choices:
        raise ValueError(f"invalid {name}")


def _number(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return value


def validate_genotype(genotype: dict[str, Any]) -> None:
    """Validate the specified domains of a JSON-compatible four-block genotype.

    ``dyn_arc`` is represented here as a nonempty array of MIDI velocities;
    ``rot_mel`` and ``rot_bass`` rotate the two rhythmic generators separately.
    Bias is continuous in its stated range; interval variance is reference-derived.
    """
    if not isinstance(genotype, dict):
        raise ValueError("genotype must be an object")  # noqa: TRY004
    try:
        a = genotype["block_a"]
        b = genotype["block_b"]
        c = genotype["block_c"]
        d = genotype["block_d"]
        for block in (a, b, c, d):
            if not isinstance(block, dict):
                raise ValueError("all four blocks must be objects")
        _integer(a["pitch_class"], "pitch_class", limits.PITCH_CLASS_MIN, limits.PITCH_CLASS_MAX)
        _integer(a["mode"], "mode", limits.MODE_MIN, limits.MODE_MAX)
        _integer(a["bpm_q"], "bpm_q", limits.BPM_MIN, limits.BPM_MAX)
        _choice(a["form_pattern"], "form_pattern", limits.FORM_PATTERNS)
        _choice(a["register_band"], "register_band", limits.REGISTER_BANDS)
        if not isinstance(a["dyn_arc"], list):
            raise ValueError("dyn_arc must be a nonempty array")
        if not a["dyn_arc"]:
            raise ValueError("dyn_arc must be a nonempty array")
        for velocity in a["dyn_arc"]:
            _integer(velocity, "dyn_arc velocity", limits.MIDI_MIN, limits.MIDI_MAX)
        bars = b["bars"]
        if not isinstance(bars, list):
            raise ValueError("bars must be a nonempty array")
        if not bars:
            raise ValueError("bars must be a nonempty array")
        for chord in bars:
            if not isinstance(chord, dict):
                raise ValueError("each chord must be an object")  # noqa: TRY004
            _choice(chord["degree"], "degree", limits.HARMONIC_DEGREES)
            _choice(chord["quality"], "quality", limits.CHORD_QUALITIES)
            _choice(chord["ext"], "ext", limits.CHORD_EXTENSIONS)
        _choice(b["cadence_type"], "cadence_type", limits.CADENCE_TYPES)
        grid = c["n_grid"]
        _integer(grid, "n_grid", min(limits.GRID_SIZES), max(limits.GRID_SIZES))
        _choice(grid, "n_grid", limits.GRID_SIZES)
        for key in ("k_mel", "k_bass"):
            _integer(c[key], key, limits.MIN_PULSES, grid - 1)
        for key in ("rot_mel", "rot_bass"):
            _integer(c[key], key, limits.MIN_ROTATION, grid - 1)
        contours = d["contour_vector"]
        if not isinstance(contours, list):
            raise ValueError("contour_vector must contain phrases")
        if not contours:
            raise ValueError("contour_vector must contain phrases")
        for phrase in contours:
            if not isinstance(phrase, list):
                raise ValueError("each contour phrase must be a nonempty array")
            if not phrase:
                raise ValueError("each contour phrase must be a nonempty array")
            for direction in phrase:
                _integer(direction, "contour direction", min(limits.CONTOUR_DIRECTIONS), max(limits.CONTOUR_DIRECTIONS))
        if _number(d["interval_var_target"], "interval_var_target") < limits.INTERVAL_VARIANCE_MIN:
            raise ValueError("interval_var_target must be nonnegative")
        if not (
            limits.CHORD_TONE_BIAS_MIN <= _number(d["chord_tone_bias"], "chord_tone_bias") <= limits.CHORD_TONE_BIAS_MAX
        ):
            raise ValueError("chord_tone_bias must be in [0.5, 0.9]")
        _integer(d["timbre_patch"], "timbre_patch", limits.MIDI_MIN, limits.MIDI_MAX)
    except KeyError as error:
        raise ValueError(f"missing genotype field: {error.args[0]}") from error
