"""One post-freeze software regression. No campaign or model execution."""
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest

from endogen.preview import preview
from tools import bug2eval_preview11 as case


class PlainTextPreview(unittest.TestCase):
    def test_one_word_bypasses_memory_with_scope_off(self):
        self.assertEqual(preview("Hello!", enabled=False),
                         dict(category="bypass", command="/complete Hello!", enabled=False, lead=None))

    def test_protected_pair_has_exactly_one_changed_line(self):
        report = case.check()
        self.assertEqual(report["parent"], "216597db42c5f3f44ae68a7fd5d5e00fc99322a0")
        row = report["cases"]["single_word_preview"]
        self.assertEqual((row["request"], row["enabled"], row["observed"], row["expected"]),
                         ("Hello!", False, "invalid", "bypass"))
        self.assertEqual(row["validation"], dict(before_exit=1, after_exit=0, protected=True,
                         timeouts=False, failure="single_word_preview regression"))
        files = case.ARCHIVE / case.NAME / "artifacts"
        before, after = (case.unpack(files / f"workspace_{part}.tar.gz") for part in ("before", "after"))
        self.assertEqual(before["verify.py"], case.VERIFIER)
        expected = before.pop(case.MODULE).replace(case.MARKER, b"            args = command\n" + case.MARKER, 1)
        self.assertEqual(after.pop(case.MODULE), expected)
        self.assertEqual(after, before)

    def test_receipt_and_archive_drift(self):
        for relative in ("receipt.json", case.NAME + "/artifacts/workspace_after.tar.gz"):
            with self.subTest(file=relative), TemporaryDirectory() as tmp:
                root = copytree(case.ARCHIVE, Path(tmp) / "copy")
                path = root / relative
                path.write_bytes(path.read_bytes().replace(b"Hello!", b"Other!") if relative.endswith("json")
                                 else path.read_bytes() + b"changed")
                with self.assertRaises(ValueError):
                    case.check(root)
