"""Inspect controlled-mutation evidence without executing archived code."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval08 as controls


class ConversationControls(unittest.TestCase):
    def test_pinned_module_and_identical_verifiers(self):
        adapter = controls.adapter
        original = adapter.CONTROLS.copy()
        report = controls.check()
        self.assertEqual(adapter.CONTROLS, original)
        self.assertEqual(set(report["cases"]), {"scope_opt_in", "scope_correction",
                                                "scope_ambiguity", "scope_nonuse"})
        for name, row in report["cases"].items():
            folder = controls.ARCHIVE/name/"artifacts"
            before, after = (adapter.unpack(folder/f"workspace_{part}.tar.gz")
                             for part in ("before", "after"))
            self.assertEqual(set(before), set(after))
            self.assertEqual({p for p in before if before[p] != after[p]}, {controls.SOURCE})
            self.assertEqual(after[controls.SOURCE], (adapter.ROOT/controls.SOURCE).read_bytes())
            self.assertEqual(row["after"]["module_sha256"], controls.SOURCE_SHA256)
            self.assertEqual(row["verifier_sha256"], adapter.sha(before["verify.py"]))
            self.assertEqual(row["kind"], "controlled mutation")
            self.assertEqual(row["validation"], dict(before_exit=1, after_exit=0,
                             failure=name+" regression", protected=True, timeouts=False))

    def test_archive_provenance_verifier_and_outcome_are_protected(self):
        adapter = controls.adapter
        original = adapter.CONTROLS.copy()
        for fault in ("label", "source", "verifier", "verdict", "receipt", "bytes"):
            with self.subTest(fault=fault), TemporaryDirectory() as temp:
                root = copytree(controls.ARCHIVE, Path(temp)/"copy")
                dest = root/"scope_correction"
                path = dest/"metadata.json"
                doc = json.loads(path.read_bytes())
                if fault == "bytes":
                    target = dest/"artifacts/workspace_after.tar.gz"
                    target.write_bytes(target.read_bytes() + b"altered")
                elif fault == "receipt":
                    path = root/"receipt.json"
                    doc = json.loads(path.read_bytes())
                    doc["cases"]["scope_correction"]["validation"]["before_exit"] = 0
                elif fault == "label":
                    doc["title"] = "historical failure"
                elif fault == "source":
                    doc["source"]["changed_files"] = []
                elif fault == "verifier":
                    doc["verification"]["protected_paths"] = []
                else:
                    doc["expected"]["before"] = "pass"
                adapter.write_json(path, doc)
                with self.assertRaises(ValueError):
                    controls.check(root)
                self.assertEqual(adapter.CONTROLS, original)

    def test_no_unverified_capture(self):
        with self.assertRaises(ValueError):
            controls.check(capture=True)
