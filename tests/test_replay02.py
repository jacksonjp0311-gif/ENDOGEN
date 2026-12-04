"""Check the published receipt using no model assets."""
import json
from pathlib import Path
import tempfile
import unittest

from tools.replay02 import EVIDENCE, recount


class ReliabilityEvidence(unittest.TestCase):
    def test_matching(self):
        result = recount(EVIDENCE)
        self.assertEqual(json.loads(json.dumps(result)), json.loads((EVIDENCE/"summary.json").read_bytes()))
        self.assertTrue(result["smoke_pass"])
        self.assertEqual(result["scientific_decision"], "HOLD")
        self.assertEqual(len(result["arms"]["raw"]["repaired_minus_arm"]["fresh_means"]), 2)

    def test_reject_changed_inputs_or_metrics(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"resource.json").write_bytes((EVIDENCE/"resource.json").read_bytes())
            for kind, path, value in [
                ("recall", ["target"], [0]),
                ("recall", ["diagnostics", 0, "repaired_gain"], 0),
                ("reset", ["history_comparisons", 0, "attention_max_error"], 1),
                ("prose", ["donor_sha256"], "wrong donor"),
                ("prose", ["raw_forced", "kl_pq"], 999),
                ("command", ["command"], "/status"),
            ]:
                with self.subTest(kind=kind, path=path):
                    rows = list(map(json.loads, (EVIDENCE/"trace.jsonl").read_bytes().splitlines()))
                    item = next(row for row in rows if row["kind"] == kind)
                    for key in path[:-1]:
                        item = item[key]
                    item[path[-1]] = value
                    (root/"trace.jsonl").write_text("\n".join(map(json.dumps, rows)), encoding="utf8")
                    with self.assertRaises(ValueError):
                        recount(root)
