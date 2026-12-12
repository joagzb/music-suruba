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
        if not math.isfinite(onset):
            raise ValueError("onsets must be finite and nonnegative; durations must be finite and positive")
        if not math.isfinite(duration):
            raise ValueError("onsets must be finite and nonnegative; durations must be finite and positive")
        if onset < 0:
            raise ValueError("onsets must be finite and nonnegative; durations must be finite and positive")
        if duration <= 0:
            raise ValueError("onsets must be finite and nonnegative; durations must be finite and positive")
        previous = math.floor(onset)
        offset = onset - previous
        if offset == 0:
            continue
        distance = min(offset, 1 - offset)
        end = onset + duration
        if previous + 1 < end <= previous + 2:
            multiplier = 2
        else:
            multiplier = 1
        total += multiplier / distance
    return total / len(events)
