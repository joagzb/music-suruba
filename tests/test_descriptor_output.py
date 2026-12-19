import contextlib
import io
import json
import random
import tempfile
import unittest
from pathlib import Path

import numpy as np
from test_genotype import seed

from music.transform import refresh_features
from music.validators import validate_record


class DescriptorOutputTests(unittest.TestCase):
    def test_main_prints_descriptor_without_creating_audio_or_changing_dataset(self):
        import main

        songs = []
        for index in range(3):
            song = seed(f"seed_{index}")
            song["genotype"]["macro"]["pitch_class"] = index
            song["user_rating"] = 7 + index
            refresh_features(song)
            songs.append(song)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "songs.json"
            path.write_text(json.dumps(songs), encoding="utf-8")
            before = path.read_bytes()
            output = io.StringIO()
            random_state = random.getstate()
            numpy_state = np.random.get_state()
            try:
                random.seed(1)
                np.random.seed(1)
                with contextlib.redirect_stdout(output):
                    main.main([str(path)])
            finally:
                random.setstate(random_state)
                np.random.set_state(numpy_state)
            result = json.loads(output.getvalue())
            validate_record(result)
            self.assertIsNone(result["user_rating"])
            self.assertIsNone(result["phenotype_metrics"]["lufs_normalized"])
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(Path(directory).iterdir()), [path])
