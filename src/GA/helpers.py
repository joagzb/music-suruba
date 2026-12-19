from collections.abc import Sequence

import numpy as np


def roulette_wheel_selection(classes_probabilities: Sequence[float]) -> int:
    """Sample an index from nonnegative weights with a positive total."""
    probabilities = np.array(classes_probabilities) / np.sum(classes_probabilities)

    return int(np.random.choice(len(classes_probabilities), p=probabilities))
