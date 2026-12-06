"""Deterministic repair helpers for symbolic music events."""

import math
from collections.abc import Sequence
from fractions import Fraction

from evo_music import DataContraints as limits

def snap_timing(
    onset: float, duration: float, *, n_grid: int, beats_per_bar: float
) -> tuple[float, float]:
    """Snap a note onset and duration to a bar subdivision grid.

    Times are in beats. Half-grid ties round upward; durations are at least
    one grid step. The caller supplies bar length because meter may vary.
    """
    if isinstance(n_grid, bool) or not isinstance(n_grid, int) or n_grid not in limits.GRID_SIZES:
        raise ValueError("n_grid must be 8, 12 or 16")
    values = (onset, duration, beats_per_bar)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
        raise ValueError("timing values must be finite numbers")
    if onset < 0 or duration <= 0 or beats_per_bar <= 0:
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
    if isinstance(pitch, bool) or not isinstance(pitch, int) or not limits.MIDI_MIN <= pitch <= limits.MIDI_MAX:
        raise ValueError("pitch must be a MIDI integer in [0, 127]")
    if isinstance(key_root, bool) or not isinstance(key_root, int) or not limits.PITCH_CLASS_MIN <= key_root <= limits.PITCH_CLASS_MAX:
        raise ValueError("key_root must be a pitch class in [0, 11]")
    if isinstance(mode, bool) or not isinstance(mode, int) or mode not in (limits.MODE_MIN, limits.MODE_MAX):
        raise ValueError("mode must be 0 (minor) or 1 (major)")
    if not isinstance(unresolved_dissonance, bool):
        raise ValueError("unresolved_dissonance must be a boolean")
    if not chord_tones or any(isinstance(v, bool) or not isinstance(v, int) or not limits.PITCH_CLASS_MIN <= v <= limits.PITCH_CLASS_MAX for v in chord_tones):
        raise ValueError("chord_tones must contain pitch classes in [0, 11]")
    degrees = (0, 2, 3, 5, 7, 8, 10) if mode == 0 else (0, 2, 4, 5, 7, 9, 11)
    scale = {(key_root + degree) % 12 for degree in degrees}
    if not unresolved_dissonance and pitch % 12 in scale:
        return pitch
    targets = set(chord_tones) if unresolved_dissonance else scale | set(chord_tones)
    return min((candidate for candidate in range(limits.MIDI_MIN, limits.MIDI_MAX + 1) if candidate % 12 in targets), key=lambda candidate: (abs(candidate - pitch), candidate))
