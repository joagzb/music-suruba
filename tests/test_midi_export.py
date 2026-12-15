import tempfile
import unittest
from pathlib import Path

import pretty_midi
from music.midi import export_section
from test_music_seeds import seed


class MidiExportTests(unittest.TestCase):
    def test_writes_melody_and_harmony_tracks(self):
        value = seed()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "section.mid"
            export_section(value, path)
            midi = pretty_midi.PrettyMIDI(str(path))
            self.assertEqual(len(midi.instruments), 2)
            melody_pitches = []
            for note in midi.instruments[0].notes:
                melody_pitches.append(note.pitch)
            harmony_pitches = []
            for note in midi.instruments[1].notes:
                harmony_pitches.append(note.pitch)
            self.assertEqual(melody_pitches, [60, 62, 64, 67])
            self.assertEqual(harmony_pitches, [48, 52, 55])
            self.assertAlmostEqual(
                midi.instruments[0].notes[-1].end, 4 * 60 / 110, places=2
            )
            self.assertEqual(
                (
                    midi.time_signature_changes[0].numerator,
                    midi.time_signature_changes[0].denominator,
                ),
                (4, 4),
            )

    def test_wont_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "section.mid"
            path.write_bytes(b"existing")
            with self.assertRaises(FileExistsError):
                export_section(seed(), path)
            self.assertEqual(path.read_bytes(), b"existing")


if __name__ == "__main__":
    unittest.main()
