"""Select positively rated references for symbolic imitation."""

import math
from collections.abc import Sequence

from DataContraints import REFERENCE_RATING_MIN
from music.fitness.hybrid import normalize_rating


def top_reference_indices(ratings: Sequence[float]) -> list[int]:
    """Return indices rated at least 7 or in the highest quarter, including ties.

    The highest quarter contains at least ``ceil(n / 4)`` entries; all entries
    tied at its cutoff are included. Results preserve the input order.
    """
    if not ratings:
        raise ValueError("ratings must not be empty")
    for rating in ratings:
        normalize_rating(rating)
    count = math.ceil(len(ratings) / 4)
    cutoff = sorted(ratings, reverse=True)[count - 1]
    selected = []
    for index, rating in enumerate(ratings):
        if rating >= REFERENCE_RATING_MIN:
            selected.append(index)
        elif rating >= cutoff:
            selected.append(index)
    return selected
