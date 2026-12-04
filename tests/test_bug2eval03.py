"""Read the two published preservation pairs without importing Bug2Eval."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval03 as lab


class PreservationCases(unittest.TestCase):
    def test_snapshots_match_published_module_and_old_registry_is_unchanged(self):
        original = dict(lab.adapter.CONTROLS)
        report = lab.check(lab.ARCHIVE)
        self.assertEqual(lab.adapter.CONTROLS, original)
        self.assertEqual(set(report["cases"]), {"target_term", "zero_donor"})
        module_hash = lab.adapter.sha((lab.adapter.ROOT/"endogen/preservation.py").read_bytes())
        for case in report["cases"].values():
            self.assertEqual(case["after"]["module_sha256"], module_hash)
            self.assertNotEqual(case["before"]["module_sha256"], module_hash)
            self.assertEqual(case["kind"], "controlled mutation")

    def test_changed_contract_and_verdict_rejected(self):
        for target in ("contract", "verdict"):
            with self.subTest(target=target), TemporaryDirectory() as tmp:
                root = copytree(lab.ARCHIVE, Path(tmp)/"copy")
                p = root/("zero_donor/metadata.json" if target == "contract" else "receipt.json")
                obj = json.loads(p.read_bytes())
                if target == "contract":
                    obj["verification"]["protected_paths"] = []
                else:
                    obj["cases"]["target_term"]["validation"]["before_exit"] = 0
                lab.adapter.write_json(p, obj)
                with self.assertRaisesRegex(ValueError, "Unexpected verifier|Validation receipt mismatch"):
                    lab.check(root)
                self.assertFalse(set(lab.CONTROLS).intersection(lab.adapter.CONTROLS))
