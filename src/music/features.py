from music.types import MusicData


def build_feature_vector_12d(g: MusicData) -> list[float]:
    m = g["macro"]
    h = g["harmony"]
    r = g["rhythm"]
    c = g["contour_timbre"]
    t = c["timbre_profile"]
    return [
        round(m["pitch_class"] / 12, 4),
        float(m["mode"]),
        round((m["bpm_q"] - 65) / 100, 4),
        round(sum(m["dyn_arc"]) / 4, 4),
        h["harmonic_complexity"],
        round(r["mel_euclidean"]["k"] / r["mel_euclidean"]["n"], 4),
        round(r["bass_euclidean"]["k"] / r["bass_euclidean"]["n"], 4),
        r["syncopation_target"],
        c["note_density"],
        t["brightness"],
        t["attack"],
        t["roughness"],
    ]


def refresh_features(record: MusicData) -> None:
    record["phenotype_metrics"]["feature_vector_12d"] = build_feature_vector_12d(
        record["genotype"]
    )
