"""Offline provenance checks. Do not execute any archived Python here."""
import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval07 as cases


class HistoricalParserCases(unittest.TestCase):
    def test_original_and_reference(self):
        report = cases.check()
        self.assertEqual(report["parent"], "3a40e61c663a7c4a624aa5cd594e4969bda869d5")
        self.assertEqual(set(report["cases"]), {"comma_choices", "double_question", "ask_spaces"})
        for name, row in report["cases"].items():
            self.assertEqual(row["kind"], "historical reduced reproduction")
            self.assertEqual(row["before"]["module_sha256"], cases.EXCERPT_HASH)
            self.assertNotEqual(row["after"]["module_sha256"], cases.EXCERPT_HASH)
            self.assertEqual(row["validation"]["before_exit"], 1)
            self.assertEqual(row["validation"]["after_exit"], 0)
            self.assertTrue(row["validation"]["protected"])
            self.assertNotEqual(row["observed"], row["expected"])
            self.assertEqual(row["verifier_sha256"], cases.adapter.sha(cases.verifier(name)))

    def test_tamper_rejected(self):
        adapter = cases.adapter
        inherited = adapter.snapshots, adapter.unpack
        for fault in ("archive", "source", "verifier", "verdict", "receipt"):
            with self.subTest(fault=fault), TemporaryDirectory() as tmp:
                copy = copytree(cases.ARCHIVE, Path(tmp)/"copy")
                dest = copy/"double_question"
                path = dest/"metadata.json"
                meta = json.loads(path.read_bytes())
                if fault == "archive":
                    data = dest/"artifacts/workspace_before.tar.gz"
                    data.write_bytes(data.read_bytes() + b"changed")
                elif fault == "receipt":
                    path = copy/"receipt.json"
                    meta = json.loads(path.read_bytes())
                    meta["parent"] = "0"*40
                elif fault == "source":
                    meta["source"]["changed_files"] = [cases.CLI]
                elif fault == "verifier":
                    meta["verification"]["protected_paths"] = []
                else:
                    meta["expected"]["before"] = "pass"
                adapter.write_json(path, meta)
                with self.assertRaises(ValueError):
                    cases.check(copy)
                self.assertEqual((adapter.snapshots, adapter.unpack), inherited)

    def test_historical_and_repaired_dependencies(self):
        case = cases.ARCHIVE/"ask_spaces"/"artifacts"
        before, after = (cases.unpack(case/f"workspace_{side}.tar.gz") for side in ("before", "after"))
        self.assertEqual(set(after)-set(before), {cases.NEW})
        self.assertEqual({k for k in before if before[k] != after[k]}, {cases.CLI})
        self.assertEqual(after[cases.NEW], (cases.adapter.ROOT/cases.NEW).read_bytes())
        self.assertEqual(after[cases.CLI], cases.excerpt((cases.adapter.ROOT/cases.CLI).read_bytes()))
        self.assertEqual(before["verify.py"], after["verify.py"])

    def test_no_unverified_capture(self):
        with self.assertRaises(ValueError):
            cases.check(capture=True)
