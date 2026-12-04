"""The registered conversation must be routable before model loading."""
import tempfile
import unittest
from pathlib import Path

from endogen.scope08 import translate, Clarify
from tools.panel08 import schedule, PANEL
from tools.smoke08 import fresh


class Panel(unittest.TestCase):
    def test_schedule(self):
        cases = list(schedule())
        self.assertEqual(len(set((g, c) for g, c, line in cases)), 44)
        for g, c, line in cases:
            address = PANEL[g]["address"]
            if c == "ambiguous":
                with self.assertRaises(Clarify):
                    translate(line, True)
                continue
            if c in ("initial", "latest", "absent"):
                expected = "/query " + address
            elif c in ("teach", "conflict", "replace"):
                value = (("green tea", "soda", "lemon tea"), ("red red", "pink", "purple!"))[g]
                expected = ("/replace " if c == "replace" else "/teach ") + address + " " + value[
                    ("teach", "conflict", "replace").index(c)]
            elif c == "cross":
                expected = "/query " + PANEL[1-g]["address"]
            elif c == "forget":
                expected = "/forget " + address
            elif c == "related":
                expected = "/chat " + line
            else:
                expected = line
            self.assertEqual(translate(line, True), expected)
            self.assertEqual(translate(line, False), line)

    def test_no_scored_input_reuse(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fresh(root)
            folder = root / "evidence" / "prior"
            folder.mkdir(parents=True)
            (folder / "trace.jsonl").write_text('{"canonical":"/query favorite drink"}\n')
            with self.assertRaisesRegex(ValueError, "already scored"):
                fresh(root)
