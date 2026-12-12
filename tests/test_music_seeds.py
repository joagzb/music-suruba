import json
import tempfile
import unittest
from pathlib import Path

from music.arrangements import load_seeds


def seed():
    return {
        "schema_version": "1.0",
        "chromosome_id": "verse",
        "metadata": {
            "role": "verse",
            "tempo_bpm": 110,
            "time_signature": [4, 4],
            "key_root_pc": 0,
            "mode": "major",
            "quantization_step": 0.25,
        },
        "genes": {
            "melody_midi": [60, 62, 64, 67],
            "rhythm_beats": [1, 1, 1, 1],
            "harmony_chords": [{"root_pc": 0, "quality": "maj", "duration_beats": 4}],
            "timbre_gm_program": 0,
            "dynamics_velocity": [80, 80, 80, 80],
        },
    }


class SeedTests(unittest.TestCase):
    def load(self, value):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "seeds.json"
            path.write_text(json.dumps(value), encoding="utf-8")
            return load_seeds(path)

    def test_loads_valid_json_array(self):
        value = [seed()]
        self.assertEqual(self.load(value), value)

    def test_rejects_mismatched_event_lengths(self):
        value = seed()
        value["genes"]["dynamics_velocity"].pop()
        with self.assertRaises(ValueError):
            self.load([value])

    def test_rejects_mismatched_harmony_and_incomplete_measures(self):
        value = seed()
        value["genes"]["harmony_chords"][0]["duration_beats"] = 3
        with self.assertRaises(ValueError):
            self.load([value])
        value["genes"]["rhythm_beats"] = [0.5, 0.5, 0.5, 0.5]
        value["genes"]["harmony_chords"][0]["duration_beats"] = 2
        with self.assertRaises(ValueError):
            self.load([value])

    def test_rejects_values_off_quantization_grid(self):
        value = seed()
        value["genes"]["rhythm_beats"] = [0.3, 0.7, 1, 2]
        with self.assertRaises(ValueError):
            self.load([value])


if __name__ == "__main__":
    unittest.main()
