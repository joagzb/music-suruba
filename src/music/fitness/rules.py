"""Hard descriptor constraints; no claims about unheard music."""

from music.helper import validate_genotype
from music.types import MusicData


def rule_score(g: MusicData) -> float:
    validate_genotype(g)
    return 1.0
