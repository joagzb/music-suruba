"""Quantized Euclidean rhythms for symbolic music chromosomes."""

from evo_music.DataContraints import GRID_SIZES, MIN_PULSES, MIN_ROTATION

def euclidean_rhythm(pulses: int, grid: int, rotation: int = 0) -> list[int]:
    """Distribute pulses with Bjorklund's algorithm and rotate right.

    Only the project's supported grid sizes and pulse ranges are accepted.
    """
    if any(isinstance(value, bool) or not isinstance(value, int) for value in (pulses, grid, rotation)):
        raise ValueError("pulses, grid and rotation must be integers")
    if grid not in GRID_SIZES or not MIN_PULSES <= pulses < grid or not MIN_ROTATION <= rotation < grid:
        raise ValueError("invalid Euclidean rhythm parameters")

    counts = []
    remainders = [pulses]
    divisor = grid - pulses
    level = 0
    while True:
        counts.append(divisor // remainders[level])
        remainders.append(divisor % remainders[level])
        divisor = remainders[level]
        level += 1
        if remainders[level] <= 1:
            break
    counts.append(divisor)
    pattern = []

    def build(current: int) -> None:
        if current == -1:
            pattern.append(0)
        elif current == -2:
            pattern.append(1)
        else:
            for _ in range(counts[current]):
                build(current - 1)
            if remainders[current]:
                build(current - 2)

    build(level)
    if rotation:
        pattern = pattern[-rotation:] + pattern[:-rotation]
    return pattern
