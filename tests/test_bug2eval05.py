"""Check immutable Bug2Eval evidence without executing archived workspaces."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval05 as cases


class CaseContracts05(unittest.TestCase):
    def test_provenance_and_immutable_verifiers(self):
        report = cases.check()
        self.assertEqual(set(report["cases"]), set(cases.HISTORICAL) | set(cases.CONTROLS))
        for name, row in report["cases"].items():
            historical = name in cases.HISTORICAL
            expected = "historical reduced reproduction" if historical else "controlled mutation"
            self.assertEqual(row["kind"], expected)
            self.assertNotEqual(row["before"]["module_sha256"], row["after"]["module_sha256"])
            verifier = cases.HISTORICAL[name] if historical else cases.CONTROLS[name][-1]
            self.assertEqual(row["verifier_sha256"], cases.adapter.sha(verifier.encode()))
            self.assertEqual(row["validation"]["failure"], name + " regression")
            if not historical:
                actual = (cases.adapter.ROOT / "endogen/dialog.py").read_bytes()
                self.assertEqual(row["after"]["module_sha256"], cases.adapter.sha(actual))

    def test_bad_archive_label_or_receipt(self):
        old = cases.adapter.snapshots
        saved = dict(cases.adapter.CONTROLS)
        for fault in ("archive", "label", "receipt"):
            with self.subTest(fault=fault), TemporaryDirectory() as tmp:
                root = copytree(cases.ARCHIVE, Path(tmp) / "copy")
                if fault == "archive":
                    path = root / "ambiguous_read/artifacts/workspace_before.tar.gz"
                    path.write_bytes(path.read_bytes() + b"x")
                elif fault == "label":
                    path = root / "write_separator/metadata.json"
                    data = json.loads(path.read_bytes())
                    data["title"] = "injected"
                    cases.adapter.write_json(path, data)
                else:
                    path = root / "receipt.json"
                    data = json.loads(path.read_bytes())
                    data["cases"]["preload_digest"]["validation"]["after_exit"] = 1
                    cases.adapter.write_json(path, data)
                with self.assertRaises(ValueError):
                    cases.check(root)
                self.assertIs(cases.adapter.snapshots, old)
                self.assertEqual(cases.adapter.CONTROLS, saved)
