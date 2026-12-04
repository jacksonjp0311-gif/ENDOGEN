"""Verify both question controls without executing either archived snapshot."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval04 as cases


class AskCaseContracts(unittest.TestCase):
    def test_sources_and_verifiers(self):
        adapter = cases.harness.adapter
        expected = adapter.sha((adapter.ROOT / "endogen/ask.py").read_bytes())
        report = cases.check()
        self.assertEqual(set(report["cases"]), {"ask_binding", "ask_boundary"})
        for name, row in report["cases"].items():
            self.assertEqual(row["kind"], "controlled mutation")
            self.assertEqual(row["after"]["module_sha256"], expected)
            self.assertNotEqual(row["before"]["module_sha256"], expected)
            self.assertEqual(row["verifier_sha256"], adapter.sha(cases.CONTROLS[name][-1].encode()))

    def test_corruption_and_registry_restoration(self):
        saved = dict(cases.harness.CONTROLS)
        previous = dict(cases.harness.adapter.CONTROLS)
        for fault in ("archive", "verifier", "receipt"):
            with self.subTest(fault=fault), TemporaryDirectory() as tmp:
                root = copytree(cases.ARCHIVE, Path(tmp) / "copy")
                if fault == "archive":
                    path = root / "ask_binding/artifacts/workspace_before.tar.gz"
                    path.write_bytes(path.read_bytes() + b"extra")
                elif fault == "verifier":
                    path = root / "ask_boundary/metadata.json"
                    data = json.loads(path.read_bytes())
                    data["verification"]["protected_paths"] = []
                    cases.harness.adapter.write_json(path, data)
                else:
                    path = root / "receipt.json"
                    data = json.loads(path.read_bytes())
                    data["cases"]["ask_binding"]["validation"]["after_exit"] = 1
                    cases.harness.adapter.write_json(path, data)
                with self.assertRaises(ValueError):
                    cases.check(root)
                self.assertEqual(cases.harness.CONTROLS, saved)
                self.assertEqual(cases.harness.adapter.CONTROLS, previous)
