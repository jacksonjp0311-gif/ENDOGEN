import io
import json
import unittest

from endogen.preview import run, preview
from tools.parser11 import zero_upper


class PreviewTests(unittest.TestCase):
    def test_opt_in_and_scope(self):
        target = io.StringIO()
        run(["Who should we contact for project oak?\n", "/scope on\n",
             "Who should we contact for project oak?\n", "/scope off\n", "/quit\n",
             "/scope on\n"], target, True)
        rows = list(map(json.loads, target.getvalue().splitlines()))
        self.assertEqual([r["category"] for r in rows], ["bypass","scope","contextual","scope","control"])
        self.assertEqual(rows[2]["command"], "/query oak contact")
        self.assertFalse(rows[-1]["enabled"])

    def test_no_implied_consent(self):
        self.assertEqual(preview("Remember that my favorite pet is likely fish.", True)["category"], "clarify")
        self.assertEqual(preview("/teach favorite pet likely fish", True)["category"], "change")
        self.assertEqual(preview("/chat Remember that my favorite pet is fish.", True)["category"], "bypass")
        self.assertEqual(preview("/ask What is oak's color?", True)["command"], "/query oak color")
        for s in ["/scope on\n/teach oak time late", "/scope no", "/forget", "/other", "/query a b c"]:
            self.assertEqual(preview(s)["category"], "invalid")

    def test_exact_if_independent(self):
        for n in (1, 3, 60, 1000000):
            self.assertAlmostEqual((1-zero_upper(n))**n, .05, places=9)
        for n in (0, -1, False, 1.1):
            with self.assertRaises(ValueError):
                zero_upper(n)
