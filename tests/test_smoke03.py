"""Exercise the offline exposure path with CPU tensors and no model files."""
import gzip
import hashlib
import io
import json
import struct
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import torch

from tools.smoke03 import PROSE, prose, vector


class TinySession:
    """The ordinary completion always runs without a memory read."""

    def __init__(self, index):
        self.rt = self.text = self
        self.prompt, self.suffix = PROSE[index]
        self.h = torch.tensor([[0.5, -0.25]], dtype=torch.float32)

    def encode(self, text):
        return {self.prompt: [0], self.suffix: [1], self.prompt + self.suffix: [0, 1]}[text]

    @staticmethod
    def head(x):
        return torch.cat((x, -x), dim=1)

    def native(self, prompts):
        if prompts != [[0]]:
            raise AssertionError("Unexpected baseline input")
        return self.head(self.h)

    def execute(self, line, observe):
        if line != self.prompt:
            raise AssertionError("Unexpected completion input")
        observe(0, self.h, torch.zeros_like(self.h), self.head(self.h)[0])
        return {"status": "completion", "active": False}


class PreservationSmoke(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.trace = Path(tmp.name) / "trace.jsonl"

    def check_vector(self, key, expected):
        payload = gzip.decompress((self.trace.parent / "vectors" / (key + ".f32.gz")).read_bytes())
        self.assertEqual(hashlib.sha256(payload).hexdigest(), key)
        self.assertEqual(payload, struct.pack(f"<{expected.numel()}f", *expected.flatten().tolist()))

    def test_vector_hash_deduplication_and_rejections(self):
        x = torch.tensor([[0.5, 2.0], [1.0, -3.0]], dtype=torch.float32).T
        key = vector(self.trace, x)
        self.check_vector(key, x)
        self.assertEqual(vector(self.trace, x.contiguous()), key)
        for invalid in (x.double(), torch.tensor([float("nan")]), torch.tensor([float("inf")])):
            with self.assertRaises(ValueError):
                vector(self.trace, invalid)
        self.assertEqual(len(list((self.trace.parent / "vectors").iterdir())), 1)

    def test_unscaled_first_and_later_pairs(self):
        first = (torch.tensor([[0.25, 1.0]]), torch.tensor([[-0.25, 0.5]]))
        second = (torch.tensor([[1.5, -1.0]]), torch.tensor([[0.5, -1.5]]))
        retained = (torch.tensor([[-1.0, 2.0]]), torch.tensor([[0.0, -0.5]]))
        # The known revision "gold" has no second ordinal. The other binding
        # has a second ordinal both before and after revising the first.
        for j, pairs in enumerate(([("initial", second), ("latest", None)],
                                   [("other", second), ("retained", retained)])):
            app = TinySession(j)
            with redirect_stdout(io.StringIO()):
                prose(self.trace, 0, j, app, first, pairs)
            row = json.loads(self.trace.read_bytes().splitlines()[-1])
            self.assertEqual((row["case"], row["target"], row["prompt"]), (j, 1, app.prompt))
            self.assertFalse(row["reply"]["active"])
            self.assertEqual(row["max_auto_error"], 0)
            self.assertEqual(row["automatic"]["kl_pq"], 0)
            ids = row["vectors"]
            self.check_vector(ids["recipient"], app.h)
            self.check_vector(ids["base"], app.head(app.h))
            self.assertEqual(ids["base"], ids["automatic"])
            for prefix, d in zip(("", "raw_"), first, strict=True):
                self.assertEqual(ids[prefix+"donor"], row[prefix+"donor_sha256"])
                self.check_vector(ids[prefix+"donor"], d)
                self.check_vector(ids[prefix+"forced"], app.head(app.h + d))
                self.assertEqual(row[prefix+"actual_norm"], float(d.norm()))
                self.assertGreater(row[prefix+"forced"]["kl_pq"], 0)
            expected = [(case, arm, d) for case, pair in pairs if pair is not None
                        for arm, d in zip(("repaired", "raw"), pair, strict=True)]
            for r, (case, arm, d) in zip(row["second"], expected, strict=True):
                self.assertEqual((r["case"], r["arm"]), (case, arm))
                self.check_vector(r["donor_sha256"], d)
                self.check_vector(r["logits"], app.head(app.h + d))
                self.assertEqual(r["donor_norm"], float(d.norm()))
                self.assertEqual(r["actual_norm"], float(d.norm()))
                self.assertGreater(r["metrics"]["kl_pq"], 0)
