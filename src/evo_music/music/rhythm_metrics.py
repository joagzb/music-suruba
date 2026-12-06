"""Metrics over symbolic note events measured in unit strong-beat intervals."""

import math
from collections.abc import Sequence


def wnbd(events: Sequence[tuple[float, float]]) -> float:
    """Compute the requested weighted note-to-beat distance.

    Each event is ``(onset, duration)`` in beat units; consecutive strong
    beats are one unit apart, beginning at zero. Empty input is undefined.
    """
    if not events:
        raise ValueError("WNBD requires at least one note")
    total = 0.0
    for onset, duration in events:
        if not math.isfinite(onset) or not math.isfinite(duration) or onset < 0 or duration <= 0:
            raise ValueError("onsets must be finite and nonnegative; durations must be finite and positive")
        previous = math.floor(onset)
        offset = onset - previous
        if offset == 0:
            continue
        distance = min(offset, 1 - offset)
        end = onset + duration
        multiplier = 2 if previous + 1 < end <= previous + 2 else 1
        total += multiplier / distance
    return total / len(events)
