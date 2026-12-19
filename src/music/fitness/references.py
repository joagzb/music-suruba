from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from DataContraints import REFERENCE_QUARTILE_DIVISOR, REFERENCE_RATING_MIN
from music.fitness.evaluation import normalize_rating

if TYPE_CHECKING:
    from music.types import MusicData


def top_reference_indices(ratings: Sequence[float]) -> list[int]:
    """Return indices rated at least 7 or in the highest quarter, including ties.

    The highest quarter rounds up to a whole number of entries; all entries
    tied at its cutoff are included. Results preserve the input order.
    """
    if not ratings:
        raise ValueError("ratings must not be empty")

    for rating in ratings:
        normalize_rating(rating)

    quartile_count = math.ceil(len(ratings) / REFERENCE_QUARTILE_DIVISOR)
    cutoff = sorted(ratings, reverse=True)[quartile_count - 1]
    reference_indices = []
    for index, rating in enumerate(ratings):
        if rating >= REFERENCE_RATING_MIN or rating >= cutoff:
            reference_indices.append(index)

    return reference_indices


def select_reference_genotypes(songs: list[MusicData]) -> list[MusicData]:
    ratings = []
    for song in songs:
        ratings.append(song["user_rating"])  # noqa: PERF401

    references: list[MusicData] = []
    for index in top_reference_indices(ratings):
        references.append(songs[index]["genotype"])  # noqa: PERF401

    return references
