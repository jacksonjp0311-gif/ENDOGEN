import json
from pathlib import Path
import tempfile
import unittest

from tools.replay import recount, ROOT


class SmokeReceipt(unittest.TestCase):
    def test_counts(self):
        x = recount(ROOT/"evidence/smoke")
        self.assertEqual(x["arms"]["raw"]["exact"],6)
        self.assertEqual(x["arms"]["raw"]["length"],8)
        self.assertEqual(x["arms"]["B_gate"]["exact"],8)
        self.assertEqual(x["arms"]["untouched"]["prefix"],0)
        self.assertEqual(x["distortion"]["automatic"]["kl_pq"]["mean"],0)
        self.assertGreater(x["distortion"]["forced"]["excess"]["mean"],.25)
        self.assertFalse(x["memory_limit_verified"])

    def test_target_and_donor_tampering(self):
        src=ROOT/"evidence/smoke"
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/"resource.json").write_bytes((src/"resource.json").read_bytes())
            for kind,field,new in (("recall","target",[0]),("prose","donor_sha256","tampered")):
                rows=list(map(json.loads,(src/"trace.jsonl").read_bytes().splitlines()))
                next(x for x in rows if x["kind"]==kind)[field]=new
                (d/"trace.jsonl").write_text("\n".join(map(json.dumps,rows)),encoding="utf8")
                with self.assertRaises(ValueError):
                    recount(d)
