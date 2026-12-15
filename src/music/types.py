"""Types used at the validated JSON and random-operator boundaries."""

from collections.abc import Sequence
from typing import Any, Protocol

type MusicData = dict[str, Any]


class RandomSource(Protocol):
    """The random operations required by descriptor variation."""

    def choice[T](self, seq: Sequence[T], /) -> T: ...

    def sample[T](self, population: Sequence[T], k: int, /) -> list[T]: ...

    def randint(self, a: int, b: int, /) -> int: ...

    def randrange(self, stop: int, /) -> int: ...
