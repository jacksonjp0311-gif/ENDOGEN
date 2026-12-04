"""Lightweight historical-cache checks using synthetic trace fixtures only."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools import recount_iwt as audit


class RecountTest(unittest.TestCase):
    def test_historical_boundaries(self):
        record = json.loads(audit.CACHE.read_bytes())
        self.assertEqual(record["manifest_sha256"], audit.MANIFEST)
        self.assertEqual(record["historical_status"]["release"], "HOLD")
        self.assertEqual(len(record["files_sha256"]), 14)
        expected = {"v26": 1632, "v32": 1560, "candidate": 750, "raw": 1630}
        for name, exact in expected.items():
            arm = record["arms"][name]
            self.assertEqual(arm["primary"]["n"], 1632)
            self.assertEqual(arm["primary"]["exact"], exact)
            self.assertEqual(arm["primary"]["swapped"], 0)
            self.assertEqual(arm["prose"]["forced_exposures"], 128)
            self.assertEqual(arm["prose"]["automatic_routes"], 0)
            for panel in arm["prose_by_stratum"].values():
                self.assertGreater(panel["archived_forced_ci95"][1], .25)
                self.assertFalse(panel["forced_pass"])
        raw = record["arms"]["raw"]
        self.assertEqual(raw["full_ordered"]["right_length"], 200)
        self.assertEqual(raw["full_ordered"]["exact"], 191)

    def test_stop_and_winner(self):
        row = dict(active=[1, 2], abstain=False,
                   active_steps=[dict(winner=1, active=True, stop=-1),
                                 dict(winner=2, active=True, stop=1)])
        self.assertEqual(audit.trace(row), [1, 2])
        with self.assertRaises(ValueError):
            audit.trace(dict(row, active=[1, 3]))
        row["active_steps"][0]["stop"] = 1
        with self.assertRaises(ValueError):
            audit.trace(row)

    def test_kl_and_excess_are_distinct(self):
        record = dict(base=.75, fresh=.75, full=.75, forced=.5, kl=1.25,
                      routed=False, injected=True, changed_top=False)
        lang = audit.language([record])
        self.assertEqual(lang["forced_kl_base_to_forced"], 1.25)
        self.assertEqual(lang["forced_excess_nll"], -.25)
        self.assertEqual(lang["automatic_excess_nll"], 0.)

    def test_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "fixture"
            path.write_bytes(b"original")
            expected = hashlib.sha256(b"original").hexdigest()
            self.assertEqual(audit.checked(path, expected), b"original")
            path.write_bytes(b"edited")
            with self.assertRaises(ValueError):
                audit.checked(path, expected)
