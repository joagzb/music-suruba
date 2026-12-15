"""Descriptor-level genetic operators; no symbolic notes required."""

import copy
import random

from music.features import refresh_features
from music.helper import expected_grid, validate_genotype
from music.types import MusicData, RandomSource

BLOCKS = ("macro", "harmony", "rhythm", "contour_timbre")


def repair_genotype(g: MusicData) -> MusicData:
    m, r = g["macro"], g["rhythm"]
    if m["time_signature"] == "3/4" and r["subdivision"] == "ternary":
        r["subdivision"] = "binary"
    n = expected_grid(m, r)
    for name in ("mel_euclidean", "bass_euclidean"):
        p = r[name]
        old = p["n"]
        p["k"] = max(2, min(n - 1, round(p["k"] * n / old)))
        p["rot"] = round(p["rot"] * n / old) % n
        p["n"] = n
    validate_genotype(g)
    return g


def crossover(
    left: MusicData, right: MusicData, *, rng: RandomSource = random
) -> tuple[MusicData, MusicData]:
    a, b = left["genotype"], right["genotype"]
    validate_genotype(a)
    validate_genotype(b)
    selected = rng.sample(BLOCKS, rng.randint(1, len(BLOCKS) - 1))
    for name in selected:
        a[name], b[name] = copy.deepcopy(b[name]), copy.deepcopy(a[name])
    for record in (left, right):
        repair_genotype(record["genotype"])
        refresh_features(record)
    return left, right


def _step(x: float, lo: float, hi: float, delta: float, rng: RandomSource) -> float:
    candidates = []
    for sign in (-1, 1):
        value = round(x + sign * delta, 4)
        if lo <= value <= hi:
            candidates.append(value)
    if candidates:
        return rng.choice(candidates)
    return min(hi, max(lo, x + delta))


def _mutate_macro(m: MusicData, field: str, rng: RandomSource) -> None:
    if field == "pitch":
        m["pitch_class"] = (m["pitch_class"] + rng.choice([-2, -1, 1, 2])) % 12
    elif field == "mode":
        m["mode"] = 1 - m["mode"]
    elif field == "tempo":
        m["bpm_q"] = int(_step(m["bpm_q"], 65, 165, rng.randint(2, 5), rng))
    elif field == "meter":
        m["time_signature"] = "3/4" if m["time_signature"] == "4/4" else "4/4"
    elif field == "form":
        forms = []
        for form in (
            "AAAA",
            "AAAB",
            "AABA",
            "AABB",
            "ABAA",
            "ABAB",
            "ABBA",
            "ABCA",
            "ABCD",
        ):
            if form != m["form_pattern"]:
                forms.append(form)
        m["form_pattern"] = rng.choice(forms)
    elif field == "register":
        bands = ["low", "mid", "high"]
        i = bands.index(m["register_band"])
        m["register_band"] = bands[int(_step(i, 0, 2, 1, rng))]
    elif field == "dynamics":
        i = rng.randrange(4)
        m["dyn_arc"][i] = _step(m["dyn_arc"][i], 0.2, 1, 0.05, rng)


def mutate_genotype(g: MusicData, *, rng: RandomSource = random) -> tuple[MusicData]:
    validate_genotype(g)
    m = g["macro"]
    h = g["harmony"]
    r = g["rhythm"]
    c = g["contour_timbre"]
    field = rng.choice(
        [
            "pitch",
            "mode",
            "tempo",
            "meter",
            "form",
            "register",
            "dynamics",
            "harmony",
            "mel_k",
            "mel_rot",
            "bass_k",
            "bass_rot",
            "syncopation",
            "subdivision",
            "density",
            "bias",
            "brightness",
            "attack",
            "roughness",
        ]
    )

    if field in ("pitch", "mode", "tempo", "meter", "form", "register", "dynamics"):
        _mutate_macro(m, field, rng)
    elif field == "harmony":
        h["harmonic_complexity"] = _step(h["harmonic_complexity"], 0, 1, 0.05, rng)
    elif field.startswith(("mel_", "bass_")):
        kind, key = field.split("_")
        p = r[kind + "_euclidean"]
        n = p["n"]
        p[key] = (
            int(_step(p[key], 2, n - 1, 1, rng))
            if key == "k"
            else (p[key] + rng.choice([-1, 1])) % n
        )
    elif field == "syncopation":
        r["syncopation_target"] = _step(r["syncopation_target"], 0, 1, 0.05, rng)
    elif field == "subdivision":
        if m["time_signature"] == "3/4":
            m["time_signature"] = "4/4"
            r["subdivision"] = "ternary"
        else:
            r["subdivision"] = "binary" if r["subdivision"] == "ternary" else "ternary"
    elif field == "density":
        c["note_density"] = _step(c["note_density"], 0, 1, 0.05, rng)
    elif field == "bias":
        c["chord_tone_bias"] = _step(c["chord_tone_bias"], 0.5, 0.9, 0.05, rng)
    else:
        c["timbre_profile"][field] = _step(c["timbre_profile"][field], 0, 1, 0.05, rng)
    repair_genotype(g)

    return (g,)


def mutate_music(
    individual: MusicData, *, rng: RandomSource = random
) -> tuple[MusicData]:
    mutate_genotype(individual["genotype"], rng=rng)
    refresh_features(individual)
    return (individual,)
