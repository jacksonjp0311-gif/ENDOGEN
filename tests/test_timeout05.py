"""Regression for the post-run parity control, with no live model."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import timeout05 as t


class TimeoutParity(unittest.TestCase):
    def test_actual_timeout_and_incomplete_samples(self):
        self.assertEqual(t.classify(t.observed()), "incomplete")
        for tokens, errors in (([], []), ([121], [0.]), ([121, 33], [])):
            row = dict(reply=dict(status="completion", tokens=tokens, active=False),
                       untouched=tokens, errors=errors)
            self.assertEqual(t.classify(row), "incomplete")
        row = dict(reply=dict(status="error", tokens=[4, 5], active=False),
                   untouched=[4, 5], errors=[0., 0.])
        self.assertEqual(t.classify(row), "incomplete")

    def test_requires_inactive_matched_outputs(self):
        row = dict(reply=dict(status="completion", active=False, tokens=[4, 5]),
                   untouched=[4, 5], errors=[0., 0.001])
        self.assertEqual(t.classify(row), "matched")
        for error in (0.0011, -1., float("nan"), float("inf")):
            self.assertEqual(t.classify(dict(row, errors=[0., error])), "mismatch")
        self.assertEqual(t.classify(dict(row, untouched=[4, 7])), "mismatch")
        row["reply"]["active"] = True
        self.assertEqual(t.classify(row), "mismatch")

    def test_protected_fixture(self):
        snapshot_fn = t.harness.adapter.snapshots
        control = t.check()["cases"][t.NAME]
        self.assertEqual(control["kind"], "controlled mutation")
        self.assertEqual(control["verifier_sha256"], t.harness.adapter.sha(t.VERIFY.encode()))
        with TemporaryDirectory() as tmp:
            root = copytree(t.ARCHIVE, Path(tmp) / "copy")
            path = root / t.NAME / "metadata.json"
            data = json.loads(path.read_bytes())
            data["verification"]["protected_paths"] = []
            t.harness.adapter.write_json(path, data)
            with self.assertRaises(ValueError):
                t.check(root)
        self.assertIs(t.harness.adapter.snapshots, snapshot_fn)
