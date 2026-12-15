"""Mixed-domain distance, with equal weight per descriptor family."""

from collections.abc import Sequence

from music.euclidean import euclidean_rhythm
from music.types import MusicData


def _rhythm(a: MusicData, b: MusicData) -> float:
    from math import lcm

    x = euclidean_rhythm(a["k"], a["n"], a["rot"])
    y = euclidean_rhythm(b["k"], b["n"], b["rot"])
    n = lcm(len(x), len(y))
    xx = set()
    yy = set()
    for i, value in enumerate(x):
        if value:
            xx.add(i * n // len(x))
    for i, value in enumerate(y):
        if value:
            yy.add(i * n // len(y))
    return len(xx ^ yy) / len(xx | yy)


def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs)


def musical_distance(a: MusicData, b: MusicData) -> float:
    m = a["macro"]
    h = a["harmony"]
    r = a["rhythm"]
    c = a["contour_timbre"]
    other_m = b["macro"]
    other_h = b["harmony"]
    other_r = b["rhythm"]
    other_c = b["contour_timbre"]
    pc = abs(m["pitch_class"] - other_m["pitch_class"])
    bands = ["low", "mid", "high"]
    f, other_f = m["form_pattern"], other_m["form_pattern"]
    form_differences = []
    for i in range(4):
        for j in range(i + 1, 4):
            form_differences.append((f[i] == f[j]) != (other_f[i] == other_f[j]))
    form = _mean(form_differences)
    dynamics = []
    for x, y in zip(m["dyn_arc"], other_m["dyn_arc"], strict=False):
        dynamics.append(abs(x - y) / 0.8)
    macro = _mean(
        [
            min(pc, 12 - pc) / 6,
            m["mode"] != other_m["mode"],
            abs(m["bpm_q"] - other_m["bpm_q"]) / 100,
            m["time_signature"] != other_m["time_signature"],
            form,
            abs(bands.index(m["register_band"]) - bands.index(other_m["register_band"]))
            / 2,
            _mean(dynamics),
        ]
    )
    harmony = abs(h["harmonic_complexity"] - other_h["harmonic_complexity"])
    rhythms = []
    for key in ("mel_euclidean", "bass_euclidean"):
        rhythms.append(_rhythm(r[key], other_r[key]))
    rhythms.append(abs(r["syncopation_target"] - other_r["syncopation_target"]))
    rhythms.append(r["subdivision"] != other_r["subdivision"])
    rhythm = _mean(rhythms)
    contours = [
        abs(c["note_density"] - other_c["note_density"]),
        abs(c["chord_tone_bias"] - other_c["chord_tone_bias"]) / 0.4,
    ]
    for key in ("brightness", "attack", "roughness"):
        contours.append(abs(c["timbre_profile"][key] - other_c["timbre_profile"][key]))
    contour = _mean(contours)
    return min(1, max(0, _mean([macro, harmony, rhythm, contour])))
