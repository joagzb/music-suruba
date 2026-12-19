from __future__ import annotations

from typing import TYPE_CHECKING

from DataContraints import BPM_MAX, BPM_MIN, DESCRIPTOR_DECIMAL_PLACES, DYNAMIC_ARC_LENGTH, PITCH_CLASS_COUNT

if TYPE_CHECKING:
    from music.types import MusicData


def build_feature_vector_12d(genotype: MusicData) -> list[float]:
    """Summarize pitch, tempo, mean dynamics, onset densities, and timbre in schema order."""
    macro = genotype["macro"]
    harmony = genotype["harmony"]
    rhythm = genotype["rhythm"]
    contour_timbre = genotype["contour_timbre"]
    timbre_profile = contour_timbre["timbre_profile"]
    melody_pattern = rhythm["mel_euclidean"]
    bass_pattern = rhythm["bass_euclidean"]

    return [
        round(macro["pitch_class"] / PITCH_CLASS_COUNT, DESCRIPTOR_DECIMAL_PLACES),
        float(macro["mode"]),
        round((macro["bpm_q"] - BPM_MIN) / (BPM_MAX - BPM_MIN), DESCRIPTOR_DECIMAL_PLACES),
        round(sum(macro["dyn_arc"]) / DYNAMIC_ARC_LENGTH, DESCRIPTOR_DECIMAL_PLACES),
        harmony["harmonic_complexity"],
        round(melody_pattern["k"] / melody_pattern["n"], DESCRIPTOR_DECIMAL_PLACES),
        round(bass_pattern["k"] / bass_pattern["n"], DESCRIPTOR_DECIMAL_PLACES),
        rhythm["syncopation_target"],
        contour_timbre["note_density"],
        timbre_profile["brightness"],
        timbre_profile["attack"],
        timbre_profile["roughness"],
    ]


def refresh_features(record: MusicData) -> None:
    """Synchronize the stored feature vector with the current genotype."""
    record["phenotype_metrics"]["feature_vector_12d"] = build_feature_vector_12d(record["genotype"])
