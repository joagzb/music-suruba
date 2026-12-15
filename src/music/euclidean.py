from DataContraints import GRID_SIZES, MIN_PULSES


def euclidean_rhythm(pulses: int, grid: int, rotation: int = 0) -> list[int]:
    for value in (pulses, grid, rotation):
        if type(value) is not int:
            raise ValueError("Invalid Euclidean parameters")
    if grid not in GRID_SIZES:
        raise ValueError("Invalid Euclidean parameters")
    if not MIN_PULSES <= pulses < grid:
        raise ValueError("Invalid Euclidean parameters")
    if not 0 <= rotation < grid:
        raise ValueError("Invalid Euclidean parameters")
    base = []
    for i in range(grid):
        base.append(int(i * pulses % grid < pulses))
    return base[-rotation:] + base[:-rotation] if rotation else base
