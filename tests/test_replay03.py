"""Independent archive checks, no model import or active session."""
import gzip
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

import numpy as np

from tools.lab03 import get_vector, verify_addition, endpoints, HERE, analyze
from tools.review03 import report


class ReplayEvidence(unittest.TestCase):
    def test_blob_and_matched_addition(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "vectors").mkdir()
            d = np.zeros(2048, dtype="<f4")
            d[1] = 0.5
            key = sha256(d.tobytes()).hexdigest()
            file = root / "vectors" / (key + ".f32.gz")
            file.write_bytes(gzip.compress(d.tobytes(), mtime=0))
            h = np.ones_like(d)
            verify_addition(root, h, key, 0.5, 0.5)
            with self.assertRaises(ValueError):
                verify_addition(root, h, key, 0.5, 0)
            # A recipient can lose the whole perturbation to fp32 rounding.
            with self.assertRaises(ValueError):
                verify_addition(root, h * 1e9, key, 0.5, 0.5)
            with self.assertRaises(ValueError):
                get_vector(root, key, 7)
            file.write_bytes(gzip.compress((d * 2).tobytes(), mtime=0))
            with self.assertRaises(ValueError):
                get_vector(root, key, 2048)

    def test_registered_rejection_stays_visible(self):
        with self.assertRaisesRegex(ValueError, "KL integral discrepancy"):
            analyze(HERE)
        status = report(HERE)
        self.assertFalse(status["functional_pass"])
        self.assertEqual(status["release"], "HOLD")
        self.assertEqual(status["comparisons"], 40)
        self.assertEqual(len(status["failures"]), 1)
        failure = status["failures"][0]
        self.assertEqual(failure["probe"], [1, "latest", "repaired"])
        self.assertGreater(failure["recomputed"]["32"], 1e-7)
        self.assertLess(failure["recomputed"]["64"], 1e-10)

    def test_resample_contexts(self):
        self.assertEqual(endpoints([1., 2., 7.]), [1., 7.])
