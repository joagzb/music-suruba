"""Render a symbolic seed section as a two-track MIDI file."""

from pathlib import Path
from typing import Any

import pretty_midi


def export_section(section: dict[str, Any], path: str | Path) -> None:
    """Export a validated section without overwriting an existing file.

    Harmony supports major, minor and diminished triads. Durations are in
    quarter-note beats and are converted using the section's tempo.
    """
    metadata, genes = section["metadata"], section["genes"]
    triads = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6)}
    if any(chord["quality"] not in triads for chord in genes["harmony_chords"]):
        raise ValueError("MIDI export supports maj, min and dim chord qualities")
    seconds_per_beat = 60.0 / metadata["tempo_bpm"]
    midi = pretty_midi.PrettyMIDI(initial_tempo=metadata["tempo_bpm"])
    numerator, denominator = metadata["time_signature"]
    midi.time_signature_changes.append(pretty_midi.TimeSignature(numerator, denominator, 0))
    melody = pretty_midi.Instrument(program=genes["timbre_gm_program"], name="Melody")
    harmony = pretty_midi.Instrument(program=genes["timbre_gm_program"], name="Harmony")
    beat = 0.0
    for pitch, duration, velocity in zip(
        genes["melody_midi"], genes["rhythm_beats"], genes["dynamics_velocity"]
    ):
        start = beat * seconds_per_beat
        beat += duration
        melody.notes.append(pretty_midi.Note(velocity, pitch, start, beat * seconds_per_beat))
    beat = 0.0
    for chord in genes["harmony_chords"]:
        start = beat * seconds_per_beat
        beat += chord["duration_beats"]
        for interval in triads[chord["quality"]]:
            harmony.notes.append(pretty_midi.Note(80, 48 + chord["root_pc"] + interval, start, beat * seconds_per_beat))
    midi.instruments.extend((melody, harmony))
    with open(path, "xb") as output:
        midi.write(output)
