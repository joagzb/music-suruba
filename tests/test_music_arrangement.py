import json
import tempfile
import unittest
from pathlib import Path

from evo_music.music.arrangement import assemble_sections
from evo_music.music.seeds import load_seeds
from test_music_seeds import seed


class ArrangementTests(unittest.TestCase):
    def test_assembles_sections_in_order_without_mutating_inputs(self):
        verse, chorus = seed(), seed()
        chorus["metadata"]["role"] = "chorus"
        chorus["genes"]["melody_midi"] = [72, 74, 76, 79]
        song = assemble_sections([verse, chorus], chromosome_id="song")
        self.assertEqual(song["genes"]["melody_midi"], [60, 62, 64, 67, 72, 74, 76, 79])
        self.assertEqual(song["metadata"]["role"], "song")
        self.assertEqual(verse, seed())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "song.json"
            path.write_text(json.dumps([song]), encoding="utf-8")
            self.assertEqual(load_seeds(path), [song])

    def test_rejects_incompatible_sections(self):
        verse, chorus = seed(), seed()
        chorus["metadata"]["tempo_bpm"] = 120
        with self.assertRaises(ValueError):
            assemble_sections([verse, chorus], chromosome_id="song")


if __name__ == "__main__":
    unittest.main()
