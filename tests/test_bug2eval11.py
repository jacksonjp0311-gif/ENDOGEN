"""Check historical routing and rollback evidence without executing archived workspaces."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval11 as cases


class ReliabilityRegressions(unittest.TestCase):
    def test_source_provenance_and_failure(self):
        report = cases.check()
        self.assertEqual(report["parent"], "2da308413fc3279f9e727a2757df69de6e3bcc83")
        self.assertEqual(set(report["cases"]), {"tentative_reckon", "likely_teach", "presumed_edit",
                                                "rollback_before_validation"})
        for name, row in report["cases"].items():
            files = cases.ARCHIVE/name/"artifacts"
            before, after = (cases.unpack(files/f"workspace_{side}.tar.gz")
                             for side in ("before", "after"))
            if name == cases.ROLLBACK:
                self.assertEqual(row["kind"], "historical rollback failure")
                self.assertEqual(set(before), set(after))
                self.assertEqual({k for k in before if before[k] != after[k]}, set(cases.PREVIOUS))
                for module, sha in cases.PREVIOUS.items():
                    self.assertEqual(cases.adapter.sha(before[module]), sha)
                    self.assertEqual(after[module], (cases.adapter.ROOT/module).read_bytes())
                for side, snapshot in (("before", before), ("after", after)):
                    self.assertEqual(row[side]["module_sha256"], cases.adapter.sha(snapshot[cases.ENGINE]))
                    self.assertEqual(row[side]["persistence_sha256"], cases.adapter.sha(snapshot[cases.DISK]))
            else:
                self.assertEqual(after.pop(cases.NEW), (cases.adapter.ROOT/cases.NEW).read_bytes())
                self.assertEqual(before, after)
                for module in (cases.DEP, cases.CONTEXT):
                    self.assertEqual(report["shared_sha256"][module], cases.adapter.sha(before[module]))
                self.assertEqual(row["before"]["module_sha256"], cases.SHA)
                self.assertEqual(row["after"]["module_sha256"], report["candidate_sha256"])
                self.assertEqual(row["kind"], "historical translator failure")
            self.assertEqual(row["verifier_sha256"], cases.adapter.sha(before["verify.py"]))
            self.assertEqual(row["validation"], dict(before_exit=1, after_exit=0,
                             failure=name+" regression", protected=True, timeouts=False))
            self.assertNotEqual(row["observed"], row["expected"])

    def test_archive_and_verdict_tampering(self):
        adapter = cases.adapter
        original = adapter.snapshots, adapter.unpack
        for fault in ("archive", "receipt", "label", "verifier", "source", "expected"):
            with self.subTest(fault=fault), TemporaryDirectory() as temp:
                root = copytree(cases.ARCHIVE, Path(temp)/"copy")
                dest = root/"likely_teach"
                path = dest/"metadata.json"
                doc = json.loads(path.read_bytes())
                if fault == "archive":
                    data = dest/"artifacts/workspace_after.tar.gz"
                    data.write_bytes(data.read_bytes()+b"changed")
                elif fault == "receipt":
                    path = root/"receipt.json"
                    doc = json.loads(path.read_bytes())
                    doc["cases"]["likely_teach"]["observed"] = "clarify"
                elif fault == "label":
                    doc["title"] = "mutation"
                elif fault == "verifier":
                    doc["verification"]["protected_paths"] = []
                elif fault == "source":
                    doc["source"]["changed_files"] = [cases.OLD]
                else:
                    doc["expected"]["before"] = "pass"
                adapter.write_json(path, doc)
                with self.assertRaises(ValueError):
                    cases.check(root)
                self.assertEqual(original, (adapter.snapshots, adapter.unpack))

    def test_capture_requires_verification(self):
        with self.assertRaises(ValueError):
            cases.check(capture=True)
