from __future__ import annotations

import math
from typing import TYPE_CHECKING, cast

import DataContraints
from DataContraints import RATING_MAX, RATING_MIN, Subdivision, TimeSignature
from music.transform import build_feature_vector_12d

if TYPE_CHECKING:
    from music.types import MusicData


def _validate_exact_fields(value: object, required_fields: tuple[str, ...]) -> None:
    if not isinstance(value, dict) or set(value) != set(required_fields):
        raise ValueError(f"Expected fields: {' '.join(required_fields)}")


def _validate_numeric_range(
    value: object, min_value: float, max_value: float, *, require_integer: bool = False
) -> None:
    # The JSON schema accepts built-in numbers only; bool is not an integer gene.
    if type(value) in (int, float):
        number = cast(float, value)
        in_range = math.isfinite(number) and min_value <= number <= max_value
        valid_type = not require_integer or type(value) is int
        if in_range and valid_type:
            return

    raise ValueError(f"Invalid numeric value {value!r}; expected [{min_value}, {max_value}]")


def calculate_expected_grid_size(macro: MusicData, rhythm: MusicData) -> int:
    """Return the pulse grid size implied by meter and subdivision."""
    if macro["time_signature"] == TimeSignature.TRIPLE.value or rhythm["subdivision"] == Subdivision.TERNARY.value:
        return DataContraints.COMPACT_GRID_SIZE

    return DataContraints.FULL_GRID_SIZE


def _validate_categorical_genes(macro: MusicData, rhythm: MusicData) -> None:
    time_signature = macro["time_signature"]
    if time_signature not in (TimeSignature.TRIPLE.value, TimeSignature.COMMON.value):
        raise ValueError("Invalid categorical gene")
    if macro["register_band"] not in DataContraints.REGISTER_BAND_VALUES:
        raise ValueError("Invalid categorical gene")

    subdivision = rhythm["subdivision"]
    if subdivision not in (Subdivision.BINARY.value, Subdivision.TERNARY.value):
        raise ValueError("Invalid categorical gene")
    if time_signature == TimeSignature.TRIPLE.value and subdivision == Subdivision.TERNARY.value:
        raise ValueError("Unsupported 3/4 ternary grid")

    form_pattern = macro["form_pattern"]
    if not isinstance(form_pattern, str) or len(form_pattern) != DataContraints.FORM_LENGTH:
        raise ValueError("Invalid form pattern")

    for section_label in form_pattern:
        if section_label not in DataContraints.FORM_SECTION_LABELS:
            raise ValueError("Invalid form pattern")


def _validate_euclidean_patterns(rhythm: MusicData, grid_size: int) -> None:
    for pattern_name in DataContraints.EUCLIDEAN_PATTERN_NAMES:
        euclidean_pattern = rhythm[pattern_name]
        _validate_exact_fields(euclidean_pattern, DataContraints.EUCLIDEAN_PATTERN_FIELDS)
        _validate_numeric_range(euclidean_pattern["n"], grid_size, grid_size, require_integer=True)
        _validate_numeric_range(euclidean_pattern["k"], DataContraints.MIN_PULSES, grid_size - 1, require_integer=True)
        _validate_numeric_range(
            euclidean_pattern["rot"], DataContraints.MIN_ROTATION, grid_size - 1, require_integer=True
        )


def validate_genotype(genotype: MusicData) -> None:
    """Validate the exact block schema and the constraints shared across blocks."""
    _validate_exact_fields(genotype, DataContraints.GENOTYPE_BLOCKS)

    macro = genotype["macro"]
    harmony = genotype["harmony"]
    rhythm = genotype["rhythm"]
    contour_timbre = genotype["contour_timbre"]

    _validate_exact_fields(macro, DataContraints.MACRO_FIELDS)
    _validate_exact_fields(harmony, DataContraints.HARMONY_FIELDS)
    _validate_exact_fields(rhythm, DataContraints.RHYTHM_FIELDS)
    _validate_exact_fields(contour_timbre, DataContraints.CONTOUR_TIMBRE_FIELDS)
    _validate_exact_fields(contour_timbre["timbre_profile"], DataContraints.TIMBRE_PROFILE_FIELDS)

    for field_name, min_value, max_value in DataContraints.MACRO_INTEGER_RANGES:
        _validate_numeric_range(macro[field_name], min_value, max_value, require_integer=True)

    _validate_categorical_genes(macro, rhythm)

    dynamic_arc = macro["dyn_arc"]
    if not isinstance(dynamic_arc, list) or len(dynamic_arc) != DataContraints.DYNAMIC_ARC_LENGTH:
        raise ValueError("Invalid dynamic arc")
    for level in dynamic_arc:
        _validate_numeric_range(level, DataContraints.DYNAMIC_MIN, DataContraints.DYNAMIC_MAX)

    _validate_euclidean_patterns(rhythm, calculate_expected_grid_size(macro, rhythm))

    normalized_values = (
        harmony["harmonic_complexity"],
        rhythm["syncopation_target"],
        contour_timbre["note_density"],
        *contour_timbre["timbre_profile"].values(),
    )
    for value in normalized_values:
        _validate_numeric_range(value, 0, 1)

    _validate_numeric_range(
        contour_timbre["chord_tone_bias"], DataContraints.CHORD_TONE_BIAS_MIN, DataContraints.CHORD_TONE_BIAS_MAX
    )


def _validate_seed_metadata(record: MusicData, parent_ids: list[str], phenotype_metrics: MusicData) -> None:
    if parent_ids:
        raise ValueError("Seed cannot have parents")

    _validate_numeric_range(record["user_rating"], RATING_MIN, RATING_MAX)
    _validate_exact_fields(record["source_metadata"], DataContraints.SOURCE_METADATA_FIELDS)
    for value in record["source_metadata"].values():
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Invalid source metadata")

    _validate_numeric_range(
        phenotype_metrics["lufs_normalized"],
        DataContraints.SEED_LOUDNESS_MIN_LUFS,
        DataContraints.SEED_LOUDNESS_MAX_LUFS,
    )


def _validate_child_metadata(
    record: MusicData, parent_ids: list[str], phenotype_metrics: MusicData, require_seed: bool
) -> None:
    if require_seed or not parent_ids:
        raise ValueError("Invalid child metadata")
    if record["user_rating"] is not None or record["source_metadata"] is not None:
        raise ValueError("Invalid child metadata")
    if phenotype_metrics["lufs_normalized"] is not None:
        raise ValueError("Child loudness is not measured")

    loudness_target = DataContraints.CHILD_LOUDNESS_TARGET_LUFS
    _validate_numeric_range(phenotype_metrics["lufs_target"], loudness_target, loudness_target)


def validate_record(record: MusicData, *, seed: bool = False) -> None:
    """Validate a rated seed or generated child, including its derived features."""
    if not isinstance(record, dict):
        raise ValueError("Record must be an object")  # noqa: TRY004 — invalid records raise ValueError.

    try:
        genotype = record["genotype"]
        validate_genotype(genotype)

        individual_id = record["individual_id"]
        if not isinstance(individual_id, str) or not individual_id.strip():
            raise ValueError("Invalid ID")

        generation = record["generation"]
        _validate_numeric_range(
            generation, DataContraints.SEED_GENERATION, DataContraints.MAX_GENERATION, require_integer=True
        )

        parent_ids = record["parent_ids"]
        if not isinstance(parent_ids, list):
            raise ValueError("Invalid parent IDs")  # noqa: TRY004 — invalid records raise ValueError.
        for parent_id in parent_ids:
            if not isinstance(parent_id, str) or not parent_id:
                raise ValueError("Invalid parent IDs")

        phenotype_metrics = record["phenotype_metrics"]
        if phenotype_metrics["feature_vector_12d"] != build_feature_vector_12d(genotype):
            raise ValueError("Stale feature vector")

        if generation == DataContraints.SEED_GENERATION:
            _validate_seed_metadata(record, parent_ids, phenotype_metrics)
        else:
            _validate_child_metadata(record, parent_ids, phenotype_metrics, seed)
    except KeyError as missing_field:
        raise ValueError(f"Missing field: {missing_field}") from missing_field


def validate_rated_song_records(songs: list[MusicData]) -> set[str]:
    """Validate rated song records and return their IDs."""
    individual_ids: set[str] = set()

    for song in songs:
        validate_record(song, seed=True)
        individual_ids.add(song["individual_id"])

    if len(individual_ids) != len(songs):
        raise ValueError("Duplicate song IDs: the dataset may contain duplicated songs")

    return individual_ids
