"""Assemble compatible symbolic sections in caller-supplied order."""

import copy
from collections.abc import Sequence
from typing import Any


def assemble_sections(
    sections: Sequence[dict[str, Any]], *, chromosome_id: str
) -> dict[str, Any]:
    """Concatenate validated sections into one chromosome without mutating them.

    The seed format has one global tempo, meter, key and instrument; sections
    must agree on those fields rather than silently losing changes.
    """
    if not sections:
        raise ValueError("sections must not be empty")
    if not isinstance(chromosome_id, str) or not chromosome_id.strip():
        raise ValueError("chromosome_id must be a nonempty string")
    first = sections[0]
    metadata_keys = ("tempo_bpm", "time_signature", "key_root_pc", "mode", "quantization_step")
    for section in sections[1:]:
        if any(section["metadata"][key] != first["metadata"][key] for key in metadata_keys):
            raise ValueError("sections must have matching tempo, meter, key, mode and quantization")
        if section["genes"]["timbre_gm_program"] != first["genes"]["timbre_gm_program"]:
            raise ValueError("sections must use the same GM program")
    song = copy.deepcopy(first)
    song["chromosome_id"] = chromosome_id
    song["metadata"]["role"] = "song"
    for section in sections[1:]:
        for key in ("melody_midi", "rhythm_beats", "harmony_chords", "dynamics_velocity"):
            song["genes"][key].extend(copy.deepcopy(section["genes"][key]))
    return song
