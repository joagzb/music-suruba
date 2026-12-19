from __future__ import annotations

from collections.abc import Sequence
from math import lcm
from typing import TYPE_CHECKING

import DataContraints
from DataContraints import GRID_SIZES, MIN_PULSES, MIN_ROTATION

if TYPE_CHECKING:
    from music.types import MusicData


def euclidean_rhythm(pulses: int, grid: int, rotation: int = 0) -> list[int]:
    """Distribute onsets across a supported grid and rotate the binary pattern."""
    for value in (pulses, grid, rotation):
        if type(value) is not int:
            raise ValueError("Invalid Euclidean parameters")

    if grid not in GRID_SIZES:
        raise ValueError("Invalid Euclidean parameters")
    if not MIN_PULSES <= pulses < grid:
        raise ValueError("Invalid Euclidean parameters")
    if not MIN_ROTATION <= rotation < grid:
        raise ValueError("Invalid Euclidean parameters")

    pattern = []
    for position in range(grid):
        pattern.append(int(position * pulses % grid < pulses))  # noqa: PERF401

    if rotation:
        return pattern[-rotation:] + pattern[:-rotation]

    return pattern


def _project_onsets(pattern: list[int], shared_grid_size: int) -> set[int]:
    onsets = set()
    for position, is_onset in enumerate(pattern):
        if is_onset:
            onsets.add(position * shared_grid_size // len(pattern))

    return onsets


def _euclidean_pattern_distance(left_pattern: MusicData, right_pattern: MusicData) -> float:
    """Compare onset sets on the smallest grid that represents both rhythms."""
    left_rhythm = euclidean_rhythm(left_pattern["k"], left_pattern["n"], left_pattern["rot"])
    right_rhythm = euclidean_rhythm(right_pattern["k"], right_pattern["n"], right_pattern["rot"])
    shared_grid_size = lcm(len(left_rhythm), len(right_rhythm))

    left_onsets = _project_onsets(left_rhythm, shared_grid_size)
    right_onsets = _project_onsets(right_rhythm, shared_grid_size)

    # Jaccard distance: the fraction of all occupied slots that do not overlap.
    return len(left_onsets ^ right_onsets) / len(left_onsets | right_onsets)


def _arithmetic_mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def _form_distance(left_form: str, right_form: str) -> float:
    """Compare which section pairs repeat, independently of their labels."""
    repeat_differences = []
    for first_section in range(DataContraints.FORM_LENGTH):
        for second_section in range(first_section + 1, DataContraints.FORM_LENGTH):
            left_repeats = left_form[first_section] == left_form[second_section]
            right_repeats = right_form[first_section] == right_form[second_section]
            repeat_differences.append(left_repeats != right_repeats)

    return _arithmetic_mean(repeat_differences)


def _macro_distance(left_macro: MusicData, right_macro: MusicData) -> float:
    pitch_difference = abs(left_macro["pitch_class"] - right_macro["pitch_class"])
    pitch_class_count = DataContraints.PITCH_CLASS_COUNT
    circular_pitch_distance = min(pitch_difference, pitch_class_count - pitch_difference) / (pitch_class_count // 2)
    tempo_range = DataContraints.BPM_MAX - DataContraints.BPM_MIN

    register_bands = DataContraints.REGISTER_BAND_VALUES
    left_register = register_bands.index(left_macro["register_band"])
    right_register = register_bands.index(right_macro["register_band"])
    register_distance = abs(left_register - right_register) / (len(register_bands) - 1)

    dynamic_distances = []
    dynamic_range = DataContraints.DYNAMIC_MAX - DataContraints.DYNAMIC_MIN
    for left_level, right_level in zip(left_macro["dyn_arc"], right_macro["dyn_arc"], strict=False):
        dynamic_distances.append(abs(left_level - right_level) / dynamic_range)

    return _arithmetic_mean(
        [
            circular_pitch_distance,
            left_macro["mode"] != right_macro["mode"],
            abs(left_macro["bpm_q"] - right_macro["bpm_q"]) / tempo_range,
            left_macro["time_signature"] != right_macro["time_signature"],
            _form_distance(left_macro["form_pattern"], right_macro["form_pattern"]),
            register_distance,
            _arithmetic_mean(dynamic_distances),
        ]
    )


def _rhythm_distance(left_rhythm: MusicData, right_rhythm: MusicData) -> float:
    distances = []
    for pattern_name in DataContraints.EUCLIDEAN_PATTERN_NAMES:
        distances.append(_euclidean_pattern_distance(left_rhythm[pattern_name], right_rhythm[pattern_name]))  # noqa: PERF401

    distances.append(abs(left_rhythm["syncopation_target"] - right_rhythm["syncopation_target"]))
    distances.append(left_rhythm["subdivision"] != right_rhythm["subdivision"])

    return _arithmetic_mean(distances)


def _contour_timbre_distance(left_contour: MusicData, right_contour: MusicData) -> float:
    bias_range = DataContraints.CHORD_TONE_BIAS_MAX - DataContraints.CHORD_TONE_BIAS_MIN
    distances = [
        abs(left_contour["note_density"] - right_contour["note_density"]),
        abs(left_contour["chord_tone_bias"] - right_contour["chord_tone_bias"]) / bias_range,
    ]
    left_timbre = left_contour["timbre_profile"]
    right_timbre = right_contour["timbre_profile"]
    for field_name in DataContraints.TIMBRE_PROFILE_FIELDS:
        distances.append(abs(left_timbre[field_name] - right_timbre[field_name]))  # noqa: PERF401

    return _arithmetic_mean(distances)


def musical_distance(left_genotype: MusicData, right_genotype: MusicData) -> float:
    """Average per-family distances for two genotypes on a zero-to-one scale."""
    macro_distance = _macro_distance(left_genotype["macro"], right_genotype["macro"])
    left_complexity = left_genotype["harmony"]["harmonic_complexity"]
    right_complexity = right_genotype["harmony"]["harmonic_complexity"]
    harmony_distance = abs(left_complexity - right_complexity)
    rhythm_distance = _rhythm_distance(left_genotype["rhythm"], right_genotype["rhythm"])
    contour_timbre_distance = _contour_timbre_distance(
        left_genotype["contour_timbre"], right_genotype["contour_timbre"]
    )

    distance = _arithmetic_mean([macro_distance, harmony_distance, rhythm_distance, contour_timbre_distance])
    return min(1, max(0, distance))
