"""No model, external runner or application launch needed for the archive checks."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval06 as controls
from tools.ledger06 import reject_replay, require_complete


class RecoveryLedger(unittest.TestCase):
    def test_completeness_requires_order_and_closure(self):
        a = ["one", "two"]
        self.assertIsNone(require_complete(a, tuple(a), True))
        for planned, observed, closed in ((a, a, 1), ([], [], True), (a, a, False),
                                         (a, ["two", "one"], True), (a, a[:1], True),
                                         (a, a + ["three"], True), (a, a + a, True),
                                         (a + a, a + a, True), (a, [[]], True),
                                         ("abc", "abc", True)):
            with self.subTest(planned=planned, observed=observed, closed=closed):
                with self.assertRaises(ValueError):
                    require_complete(planned, observed, closed)

    def test_prior_scores_cannot_be_counted_twice(self):
        prior = controls.observed()
        unseen = [(1, "initial")]
        self.assertEqual(len(prior), 4)
        self.assertIsNone(reject_replay(prior, unseen))
        for previous, proposed in ((prior, prior), (prior, unseen + prior[:1]),
                                   (prior, unseen * 2), (prior * 2, unseen)):
            with self.assertRaises(ValueError):
                reject_replay(previous, proposed)
        with self.assertRaises(ValueError):
            require_complete(prior + unseen, prior, False)


class PairedArchives(unittest.TestCase):
    def test_snapshot_bytes_and_verifier(self):
        original = controls.adapter.snapshots
        report = controls.check()
        self.assertIs(controls.adapter.snapshots, original)
        self.assertEqual(set(report["cases"]), {"partial_panel", "repeat_score", "chat_turn"})
        for name, row in report["cases"].items():
            module, (before, after) = controls.snapshots(name)
            self.assertEqual(row["kind"], "controlled mutation")
            self.assertEqual(before["verify.py"], after["verify.py"])
            self.assertNotEqual(before[module], after[module])
            self.assertEqual(row["verifier_sha256"], controls.adapter.sha(after["verify.py"]))

    def test_changed_evidence_rejected(self):
        for field in ("title", "verification", "receipt", "bytes"):
            with self.subTest(field=field), TemporaryDirectory() as temp:
                root = copytree(controls.ARCHIVE, Path(temp) / "copy")
                role = root / "chat_turn"
                if field == "bytes":
                    p = role / "artifacts/workspace_after.tar.gz"
                    p.write_bytes(p.read_bytes() + b"extra")
                else:
                    p = root / "receipt.json" if field == "receipt" else role / "metadata.json"
                    data = json.loads(p.read_bytes())
                    if field == "receipt":
                        data["cases"]["chat_turn"]["validation"]["before_exit"] = 0
                    elif field == "verification":
                        data["verification"]["protected_paths"] = []
                    else:
                        data["title"] = "historical failure"
                    controls.adapter.write_json(p, data)
                with self.assertRaises(ValueError):
                    controls.check(root)
