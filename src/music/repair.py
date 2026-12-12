"""Deterministic repair helpers for symbolic music events."""

import math
from collections.abc import Sequence
from fractions import Fraction

import DataContraints as limits


def snap_timing(onset: float, duration: float, *, n_grid: int, beats_per_bar: float) -> tuple[float, float]:
    """Snap a note onset and duration to a bar subdivision grid.

    Times are in beats. Half-grid ties round upward; durations are at least
    one grid step. The caller supplies bar length because meter may vary.
    """
    if isinstance(n_grid, bool):
        raise ValueError("n_grid must be 8, 12 or 16")
    if not isinstance(n_grid, int):
        raise ValueError("n_grid must be 8, 12 or 16")
    if n_grid not in limits.GRID_SIZES:
        raise ValueError("n_grid must be 8, 12 or 16")
    values = (onset, duration, beats_per_bar)
    for value in values:
        if isinstance(value, bool):
            raise ValueError("timing values must be finite numbers")
        if not isinstance(value, (int, float)):
            raise ValueError("timing values must be finite numbers")
        if not math.isfinite(value):
            raise ValueError("timing values must be finite numbers")
    if onset < 0:
        raise ValueError("onset must be nonnegative and duration and bar length must be positive")
    if duration <= 0:
        raise ValueError("onset must be nonnegative and duration and bar length must be positive")
    if beats_per_bar <= 0:
        raise ValueError("onset must be nonnegative and duration and bar length must be positive")
    step = Fraction(str(beats_per_bar)) / n_grid

    def nearest(value: float) -> int:
        scaled = Fraction(str(value)) / step
        return (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)

    return float(nearest(onset) * step), float(max(1, nearest(duration)) * step)


def repair_pitch(
    pitch: int,
    *,
    key_root: int,
    mode: int,
    chord_tones: Sequence[int],
    unresolved_dissonance: bool = False,
) -> int:
    """Snap out-of-scale notes or flagged dissonances to a valid pitch.

    Chord tones are pitch classes. The caller determines whether a dissonance
    is unresolved; ties are resolved toward the lower MIDI pitch.
    """
    if isinstance(pitch, bool):
        raise ValueError("pitch must be a MIDI integer in [0, 127]")
    if not isinstance(pitch, int):
        raise ValueError("pitch must be a MIDI integer in [0, 127]")
    if not limits.MIDI_MIN <= pitch <= limits.MIDI_MAX:
        raise ValueError("pitch must be a MIDI integer in [0, 127]")
    if isinstance(key_root, bool):
        raise ValueError("key_root must be a pitch class in [0, 11]")
    if not isinstance(key_root, int):
        raise ValueError("key_root must be a pitch class in [0, 11]")
    if not limits.PITCH_CLASS_MIN <= key_root <= limits.PITCH_CLASS_MAX:
        raise ValueError("key_root must be a pitch class in [0, 11]")
    if isinstance(mode, bool):
        raise ValueError("mode must be 0 (minor) or 1 (major)")
    if not isinstance(mode, int):
        raise ValueError("mode must be 0 (minor) or 1 (major)")
    if mode not in (limits.MODE_MIN, limits.MODE_MAX):
        raise ValueError("mode must be 0 (minor) or 1 (major)")
    if not isinstance(unresolved_dissonance, bool):
        raise ValueError("unresolved_dissonance must be a boolean")  # noqa: TRY004
    if not chord_tones:
        raise ValueError("chord_tones must contain pitch classes in [0, 11]")
    for tone in chord_tones:
        if isinstance(tone, bool):
            raise ValueError("chord_tones must contain pitch classes in [0, 11]")
        if not isinstance(tone, int):
            raise ValueError("chord_tones must contain pitch classes in [0, 11]")
        if not limits.PITCH_CLASS_MIN <= tone <= limits.PITCH_CLASS_MAX:
            raise ValueError("chord_tones must contain pitch classes in [0, 11]")
    if mode == 0:
        degrees = (0, 2, 3, 5, 7, 8, 10)
    else:
        degrees = (0, 2, 4, 5, 7, 9, 11)
    scale = set()
    for degree in degrees:
        scale.add((key_root + degree) % 12)
    if not unresolved_dissonance:
        if pitch % 12 in scale:
            return pitch
    if unresolved_dissonance:
        targets = set(chord_tones)
    else:
        targets = scale | set(chord_tones)
    nearest_pitch = None
    nearest_distance = None
    for candidate in range(limits.MIDI_MIN, limits.MIDI_MAX + 1):
        if candidate % 12 not in targets:
            continue
        distance = abs(candidate - pitch)
        if nearest_distance is None:
            nearest_pitch = candidate
            nearest_distance = distance
        elif distance < nearest_distance:
            nearest_pitch = candidate
            nearest_distance = distance
    if nearest_pitch is None:
        raise ValueError("no MIDI pitch matches the target pitch classes")
    return nearest_pitch
