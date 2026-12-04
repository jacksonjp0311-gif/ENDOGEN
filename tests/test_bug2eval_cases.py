"""Verify the shipped snapshots without installing or importing Bug2Eval."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from tools import bug2eval_cases as b


class CaseContracts(unittest.TestCase):
    def test_published_pairs_and_verifier_hashes(self):
        receipt = json.loads((b.ARCHIVE/"receipt.json").read_bytes())
        self.assertEqual(receipt["bug2eval_commit"], b.PIN)
        self.assertEqual(set(receipt["cases"]), set(b.NAMES))
        for name, data in receipt["cases"].items():
            with self.subTest(name=name):
                verdict = data.pop("validation")
                self.assertEqual(verdict, dict(before_exit=1, after_exit=0,
                    failure=name+" regression", protected=True, timeouts=False))
                self.assertEqual(b.inspect(b.ARCHIVE/name, name), data)
                self.assertNotEqual(data["before"]["module_sha256"], data["after"]["module_sha256"])

    def test_changed_archive_rejected(self):
        with TemporaryDirectory() as scratch:
            case = Path(scratch)/"revision"
            shutil.copytree(b.ARCHIVE/"revision", case)
            archive = case/"artifacts/workspace_after.tar.gz"
            archive.write_bytes(archive.read_bytes()+b"different")
            with self.assertRaisesRegex(ValueError, "Artifact hash"):
                b.inspect(case, "revision")

    def test_failure_must_be_the_intended_assertion(self):
        after = dict(exit_code=0, timed_out=False, argv=b.ARGV)
        before = dict(after, exit_code=1, stderr="ModuleNotFoundError: torch")
        result = dict(valid=True, verifier_integrity={"intact":True}, before=before, after=after)
        with self.assertRaises(ValueError):
            b.check_result("termination", result)
        before["stderr"] = "AssertionError: termination regression\n"
        self.assertTrue(b.check_result("termination", result)["protected"])
        before["timed_out"] = True
        with self.assertRaises(ValueError):
            b.check_result("termination", result)
        before["timed_out"] = False
        result["verifier_integrity"]["intact"] = False
        with self.assertRaises(ValueError):
            b.check_result("termination", result)
