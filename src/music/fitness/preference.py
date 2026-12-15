"""Small-data preference estimator with leave-one-out diagnostics."""

from music.fitness.distance import musical_distance
from music.fitness.hybrid import normalize_rating
from music.types import MusicData


def _distance_matrix(songs: list[MusicData]) -> list[list[float]]:
    distances = []
    for first in songs:
        row = []
        for second in songs:
            row.append(musical_distance(first["genotype"], second["genotype"]))
        distances.append(row)
    return distances


class PreferenceModel:
    def __init__(self, songs: list[MusicData]) -> None:
        if len(songs) < 2:
            raise ValueError("At least two rated songs required")
        self.songs = list(songs)
        n = len(songs)
        ratings = []
        for song in songs:
            ratings.append(song["user_rating"])
        self.mean = sum(ratings) / n
        distances = _distance_matrix(songs)
        baseline_errors = []
        for song in songs:
            baseline_errors.append(
                abs(
                    song["user_rating"]
                    - (self.mean * n - song["user_rating"]) / (n - 1)
                )
            )
        self.diagnostics: MusicData = {
            "baseline_mae": sum(baseline_errors) / n,
            "knn_mae": {},
        }
        candidates = set()
        for value in (3, 5, 7):
            candidates.add(min(value, n - 1))
        for k0 in sorted(candidates):
            errors = []
            for i, s in enumerate(songs):
                pairs = []
                for j, other in enumerate(songs):
                    if i != j:
                        pairs.append((distances[i][j], other["user_rating"]))
                errors.append(abs(s["user_rating"] - self._predict(pairs, k0)))
            self.diagnostics["knn_mae"][str(k0)] = sum(errors) / n
        self.k = int(
            min(self.diagnostics["knn_mae"], key=self.diagnostics["knn_mae"].get)
        )
        self.diagnostics["selected_k"] = self.k
        self.diagnostics["beats_baseline"] = (
            self.diagnostics["knn_mae"][str(self.k)] < self.diagnostics["baseline_mae"]
        )
        self.diagnostics["note"] = (
            "Exploratory LOO used for k selection; not an independent test."
        )

    @staticmethod
    def _predict(pairs: list[tuple[float, float]], k: int) -> float:
        ordered = sorted(pairs)
        exact = []
        for distance, rating in ordered:
            if distance < 1e-12:
                exact.append(rating)
        if exact:
            return sum(exact) / len(exact)
        nearest = ordered[:k]
        weights = []
        for distance, _rating in nearest:
            weights.append(1 / (distance + 1e-6))
        weighted_ratings = []
        for weight, (_distance, rating) in zip(weights, nearest, strict=True):
            weighted_ratings.append(weight * rating)
        return sum(weighted_ratings) / sum(weights)

    def predict(self, g: MusicData) -> float:
        pairs = []
        for song in self.songs:
            pairs.append((musical_distance(g, song["genotype"]), song["user_rating"]))
        return self._predict(pairs, self.k)

    def score(self, g: MusicData) -> float:
        return normalize_rating(self.predict(g))
