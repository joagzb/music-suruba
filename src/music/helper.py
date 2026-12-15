"""Validate descriptor chromosomes and their provenance."""

import math
from typing import cast

from music.features import build_feature_vector_12d
from music.types import MusicData


def _keys(obj: object, names: str) -> None:
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError(f"Expected fields: {names}")


def _number(x: object, lo: float, hi: float, integer: bool = False) -> None:
    if type(x) not in (int, float):
        raise ValueError(f"Invalid numeric value {x!r}; expected [{lo}, {hi}]")
    if not math.isfinite(cast(float, x)) or not lo <= cast(float, x) <= hi:
        raise ValueError(f"Invalid numeric value {x!r}; expected [{lo}, {hi}]")
    if integer and type(x) is not int:
        raise ValueError(f"Invalid numeric value {x!r}; expected [{lo}, {hi}]")


def expected_grid(m: MusicData, r: MusicData) -> int:
    return 12 if m["time_signature"] == "3/4" or r["subdivision"] == "ternary" else 16


def _validate_categories(m: MusicData, r: MusicData) -> None:
    if m["time_signature"] not in ("3/4", "4/4"):
        raise ValueError("Invalid categorical gene")
    if m["register_band"] not in ("low", "mid", "high"):
        raise ValueError("Invalid categorical gene")
    if r["subdivision"] not in ("binary", "ternary"):
        raise ValueError("Invalid categorical gene")
    if m["time_signature"] == "3/4" and r["subdivision"] == "ternary":
        raise ValueError("Unsupported 3/4 ternary grid")
    form = m["form_pattern"]
    if not isinstance(form, str) or len(form) != 4:
        raise ValueError("Invalid form pattern")
    for character in form:
        if character not in "ABCD":
            raise ValueError("Invalid form pattern")


def validate_genotype(g: MusicData) -> None:
    _keys(g, "macro harmony rhythm contour_timbre")
    m = g["macro"]
    h = g["harmony"]
    r = g["rhythm"]
    c = g["contour_timbre"]
    _keys(m, "pitch_class mode bpm_q time_signature form_pattern register_band dyn_arc")
    _keys(h, "harmonic_complexity")
    _keys(r, "mel_euclidean bass_euclidean syncopation_target subdivision")
    _keys(c, "note_density chord_tone_bias timbre_profile")
    _keys(c["timbre_profile"], "brightness attack roughness")
    for k, lo, hi in [("pitch_class", 0, 11), ("mode", 0, 1), ("bpm_q", 65, 165)]:
        _number(m[k], lo, hi, True)
    _validate_categories(m, r)
    if not isinstance(m["dyn_arc"], list) or len(m["dyn_arc"]) != 4:
        raise ValueError("Invalid dynamic arc")
    for x in m["dyn_arc"]:
        _number(x, 0.2, 1)
    n = expected_grid(m, r)
    for name in ("mel_euclidean", "bass_euclidean"):
        p = r[name]
        _keys(p, "k n rot")
        _number(p["n"], n, n, True)
        _number(p["k"], 2, n - 1, True)
        _number(p["rot"], 0, n - 1, True)
    for x in [
        h["harmonic_complexity"],
        r["syncopation_target"],
        c["note_density"],
        *c["timbre_profile"].values(),
    ]:
        _number(x, 0, 1)
    _number(c["chord_tone_bias"], 0.5, 0.9)


def _validate_seed_metadata(record: MusicData, parents: object, pm: MusicData) -> None:
    if parents:
        raise ValueError("Seed cannot have parents")
    _number(record["user_rating"], 1, 10)
    _keys(record["source_metadata"], "title artist")
    for value in record["source_metadata"].values():
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Invalid source metadata")
    _number(pm["lufs_normalized"], -14.1, -13.9)


def _validate_child_metadata(
    record: MusicData, parents: object, pm: MusicData, seed: bool
) -> None:
    if seed or not parents:
        raise ValueError("Invalid child metadata")
    if record["user_rating"] is not None or record["source_metadata"] is not None:
        raise ValueError("Invalid child metadata")
    if pm["lufs_normalized"] is not None:
        raise ValueError("Child loudness is not measured")
    _number(pm["lufs_target"], -14, -14)


def validate_record(record: MusicData, *, seed: bool = False) -> None:
    if not isinstance(record, dict):
        raise ValueError("Record must be an object")
    try:
        validate_genotype(record["genotype"])
        if (
            not isinstance(record["individual_id"], str)
            or not record["individual_id"].strip()
        ):
            raise ValueError("Invalid ID")
        gen = record["generation"]
        _number(gen, 0, 10**9, True)
        parents = record["parent_ids"]
        if not isinstance(parents, list):
            raise ValueError("Invalid parent IDs")
        for parent in parents:
            if not isinstance(parent, str) or not parent:
                raise ValueError("Invalid parent IDs")
        pm = record["phenotype_metrics"]
        if pm["feature_vector_12d"] != build_feature_vector_12d(record["genotype"]):
            raise ValueError("Stale feature vector")
        if gen == 0:
            _validate_seed_metadata(record, parents, pm)
        else:
            _validate_child_metadata(record, parents, pm, seed)
    except KeyError as e:
        raise ValueError(f"Missing field: {e}") from e
