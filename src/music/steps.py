from __future__ import annotations

import copy
import random
from collections.abc import Callable
from typing import TYPE_CHECKING

import DataContraints
from DataContraints import Subdivision, TimeSignature
from music.transform import refresh_features
from music.validators import calculate_expected_grid_size, validate_genotype, validate_record

if TYPE_CHECKING:
    from music.types import MusicData, MusicIndividual, RandomSource


def repair_genotype(genotype: MusicData) -> MusicData:
    """Rescale Euclidean pulse counts and rotations when the grid changes."""
    macro = genotype["macro"]
    rhythm = genotype["rhythm"]
    if macro["time_signature"] == TimeSignature.TRIPLE.value and rhythm["subdivision"] == Subdivision.TERNARY.value:
        rhythm["subdivision"] = Subdivision.BINARY.value

    grid_size = calculate_expected_grid_size(macro, rhythm)
    for pattern_name in DataContraints.EUCLIDEAN_PATTERN_NAMES:
        euclidean_pattern = rhythm[pattern_name]
        previous_grid_size = euclidean_pattern["n"]

        scaled_pulses = round(euclidean_pattern["k"] * grid_size / previous_grid_size)
        euclidean_pattern["k"] = max(DataContraints.MIN_PULSES, min(grid_size - 1, scaled_pulses))
        euclidean_pattern["rot"] = round(euclidean_pattern["rot"] * grid_size / previous_grid_size) % grid_size
        euclidean_pattern["n"] = grid_size

    validate_genotype(genotype)
    return genotype


def crossover(left: MusicData, right: MusicData, *, rng: RandomSource = random) -> tuple[MusicData, MusicData]:
    """Swap a random subset of whole blocks and repair both records in place."""
    left_genotype = left["genotype"]
    right_genotype = right["genotype"]
    validate_genotype(left_genotype)
    validate_genotype(right_genotype)

    block_count = rng.randint(1, len(DataContraints.GENOTYPE_BLOCKS) - 1)
    selected_blocks = rng.sample(DataContraints.GENOTYPE_BLOCKS, block_count)
    for block_name in selected_blocks:
        left_block = copy.deepcopy(right_genotype[block_name])
        right_block = copy.deepcopy(left_genotype[block_name])
        left_genotype[block_name], right_genotype[block_name] = left_block, right_block

    for record in (left, right):
        repair_genotype(record["genotype"])
        refresh_features(record)

    return left, right


def build_offspring_preparer(
    used_ids: set[str], lineage: list[MusicData]
) -> Callable[[MusicIndividual, int, int], MusicIndividual]:
    """Prepare cloned parents using the IDs and lineage of this run."""

    def prepare_offspring(child: MusicIndividual, generation: int, index: int) -> MusicIndividual:
        parent_id = child["individual_id"]
        base_id = DataContraints.CHILD_ID_TEMPLATE.format(generation=generation, index=index)
        child_id = base_id
        suffix = 1
        while child_id in used_ids:
            child_id = f"{base_id}_{suffix}"
            suffix += 1

        child.update(
            individual_id=child_id,
            generation=generation,
            parent_ids=[parent_id],
            source_metadata=None,
            user_rating=None,
        )
        child["phenotype_metrics"] = {
            "lufs_normalized": None,
            "lufs_target": float(DataContraints.CHILD_LOUDNESS_TARGET_LUFS),
            "feature_vector_12d": [],
        }
        for field_name in DataContraints.EVALUATION_FIELDS:
            child.pop(field_name, None)

        refresh_features(child)
        validate_record(child)

        used_ids.add(child_id)
        lineage.append(
            {"individual_id": child["individual_id"], "generation": generation, "parent_ids": child["parent_ids"]}
        )
        return child

    return prepare_offspring


def apply_crossover(
    left: MusicIndividual, right: MusicIndividual
) -> tuple[MusicIndividual, MusicIndividual]:
    parent_ids = list(dict.fromkeys(left["parent_ids"] + right["parent_ids"]))
    crossover(left, right)
    # Lineage entries share these lists, so retain their identity.
    left["parent_ids"][:] = parent_ids
    right["parent_ids"][:] = parent_ids
    return left, right


def _choose_bounded_step(
    value: float, min_value: float, max_value: float, step_size: float, rng: RandomSource
) -> float:
    """Choose an in-range signed step, or clamp a forward step if neither fits."""
    candidates = []
    for direction in (-1, 1):
        stepped_value = round(value + direction * step_size, DataContraints.DESCRIPTOR_DECIMAL_PLACES)
        if min_value <= stepped_value <= max_value:
            candidates.append(stepped_value)

    if candidates:
        return rng.choice(candidates)

    return min(max_value, max(min_value, value + step_size))


def _mutate_macro_gene(macro: MusicData, field: str, rng: RandomSource) -> None:  # noqa: C901
    if field == "pitch":
        pitch_offset = rng.choice(list(DataContraints.PITCH_MUTATION_OFFSETS))
        macro["pitch_class"] = (macro["pitch_class"] + pitch_offset) % DataContraints.PITCH_CLASS_COUNT
    elif field == "mode":
        macro["mode"] = DataContraints.MODE_MAX - macro["mode"]
    elif field == "tempo":
        tempo_step = rng.randint(DataContraints.TEMPO_MUTATION_MIN_STEP, DataContraints.TEMPO_MUTATION_MAX_STEP)
        macro["bpm_q"] = int(
            _choose_bounded_step(macro["bpm_q"], DataContraints.BPM_MIN, DataContraints.BPM_MAX, tempo_step, rng)
        )
    elif field == "meter":
        if macro["time_signature"] == TimeSignature.COMMON.value:
            macro["time_signature"] = TimeSignature.TRIPLE.value
        else:
            macro["time_signature"] = TimeSignature.COMMON.value
    elif field == "form":
        available_forms = []
        for form_pattern in DataContraints.MUTATION_FORM_PATTERNS:
            if form_pattern != macro["form_pattern"]:
                available_forms.append(form_pattern)  # noqa: PERF401
        macro["form_pattern"] = rng.choice(available_forms)
    elif field == "register":
        register_bands = DataContraints.REGISTER_BAND_VALUES
        band_index = register_bands.index(macro["register_band"])
        new_band_index = int(_choose_bounded_step(band_index, 0, len(register_bands) - 1, 1, rng))
        macro["register_band"] = register_bands[new_band_index]
    elif field == "dynamics":
        section_index = rng.randrange(DataContraints.DYNAMIC_ARC_LENGTH)
        dynamic_arc = macro["dyn_arc"]
        dynamic_arc[section_index] = _choose_bounded_step(
            dynamic_arc[section_index],
            DataContraints.DYNAMIC_MIN,
            DataContraints.DYNAMIC_MAX,
            DataContraints.CONTINUOUS_MUTATION_STEP,
            rng,
        )


def _mutate_rhythm_gene(macro: MusicData, rhythm: MusicData, field: str, rng: RandomSource) -> None:
    if field == "syncopation":
        rhythm["syncopation_target"] = _choose_bounded_step(
            rhythm["syncopation_target"], 0, 1, DataContraints.CONTINUOUS_MUTATION_STEP, rng
        )
    elif field == "subdivision":
        if macro["time_signature"] == TimeSignature.TRIPLE.value:
            macro["time_signature"] = TimeSignature.COMMON.value
            rhythm["subdivision"] = Subdivision.TERNARY.value
        elif rhythm["subdivision"] == Subdivision.TERNARY.value:
            rhythm["subdivision"] = Subdivision.BINARY.value
        else:
            rhythm["subdivision"] = Subdivision.TERNARY.value
    else:
        instrument, pattern_field = field.split("_")
        euclidean_pattern = rhythm[f"{instrument}_euclidean"]
        grid_size = euclidean_pattern["n"]
        if pattern_field == "k":
            euclidean_pattern["k"] = int(
                _choose_bounded_step(euclidean_pattern["k"], DataContraints.MIN_PULSES, grid_size - 1, 1, rng)
            )
        else:
            euclidean_pattern[pattern_field] = (euclidean_pattern[pattern_field] + rng.choice([-1, 1])) % grid_size


def mutate_genotype(genotype: MusicData, *, rng: RandomSource = random) -> tuple[MusicData]:
    """Mutate one gene family in place and restore coupled rhythm constraints."""
    validate_genotype(genotype)

    macro = genotype["macro"]
    harmony = genotype["harmony"]
    rhythm = genotype["rhythm"]
    contour_timbre = genotype["contour_timbre"]
    field = rng.choice(list(DataContraints.MUTATION_FIELDS))

    if field in DataContraints.MACRO_MUTATION_FIELDS:
        _mutate_macro_gene(macro, field, rng)
    elif field == "harmony":
        harmony["harmonic_complexity"] = _choose_bounded_step(
            harmony["harmonic_complexity"], 0, 1, DataContraints.CONTINUOUS_MUTATION_STEP, rng
        )
    elif field in DataContraints.RHYTHM_MUTATION_FIELDS:
        _mutate_rhythm_gene(macro, rhythm, field, rng)
    elif field == "density":
        contour_timbre["note_density"] = _choose_bounded_step(
            contour_timbre["note_density"], 0, 1, DataContraints.CONTINUOUS_MUTATION_STEP, rng
        )
    elif field == "bias":
        contour_timbre["chord_tone_bias"] = _choose_bounded_step(
            contour_timbre["chord_tone_bias"],
            DataContraints.CHORD_TONE_BIAS_MIN,
            DataContraints.CHORD_TONE_BIAS_MAX,
            DataContraints.CONTINUOUS_MUTATION_STEP,
            rng,
        )
    else:
        timbre_profile = contour_timbre["timbre_profile"]
        timbre_profile[field] = _choose_bounded_step(
            timbre_profile[field], 0, 1, DataContraints.CONTINUOUS_MUTATION_STEP, rng
        )

    repair_genotype(genotype)
    return (genotype,)


def apply_mutation(individual: MusicData, *, rng: RandomSource = random) -> tuple[MusicData]:
    """Mutate a music individual and update its derived features."""
    mutate_genotype(individual["genotype"], rng=rng)
    refresh_features(individual)

    return (individual,)
