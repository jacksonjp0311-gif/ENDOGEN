"""The two console paraphrases are explicit reads through the existing grammar."""
import io
import json
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.ask import canonicalize, USAGE
from endogen.cli import dispatch, run
from endogen.engine import Session
from endogen.reader import Reader
from test_flow import Fake, Words


FIRST = "/ask What is the color of bird?"
SECOND = "/ask Which color does bird have?"


class AskConsole(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.rt = Fake()
        self.reader = Reader.__new__(Reader)
        self.reader.factor = torch.eye(2048)
        self.app = self.reopen()

    def reopen(self, stream="one"):
        return Session(self.rt, Words(), self.temp.name, stream, tokens=1, reader=self.reader)

    def test_reset_reload_replace_rollback_and_delete(self):
        app = self.app
        self.assertEqual(dispatch(app, "/teach bird color blue blue !")["status"], "taught")
        self.assertEqual(dispatch(app, "/reset")["status"], "context_reset")
        app = self.reopen()
        before = app.open_bank().dumps()
        baseline = dispatch(app, "/query bird color")
        self.assertEqual(baseline["text"], "blue blue !")
        for form in FIRST, SECOND:
            observed = []
            answer = dispatch(app, form, lambda p, h, d, z: observed.append(p))
            self.assertEqual(answer["tokens"], baseline["tokens"])
            self.assertEqual(answer["steps"], baseline["steps"])
            self.assertEqual(observed, [0, 1, 2])
            self.assertEqual(app.open_bank().dumps(), before)
        self.assertEqual(dispatch(self.reopen("other"), FIRST)["status"], "abstain")
        self.assertEqual(dispatch(app, "/ask Which size does bird have?")["status"], "abstain")
        self.assertEqual(dispatch(app, "/replace bird color red")["status"], "replaced")
        self.assertEqual(dispatch(self.reopen(), SECOND)["text"], "red")
        self.assertEqual(dispatch(app, "/rollback")["status"], "rolled_back")
        self.assertEqual(self.reopen().open_bank().dumps(), before)
        self.assertEqual(dispatch(app, "/forget bird color")["status"], "forgotten")
        self.assertEqual(dispatch(self.reopen(), FIRST)["status"], "abstain")

    def test_no_implicit_activation(self):
        for line in ("What is the color of bird?", "Which color does bird have?",
                     "/complete What is the color of bird?", "/complete " + FIRST):
            self.assertEqual(canonicalize(line), line)
            with patch.object(self.app, "open_bank", side_effect=AssertionError("bank opened")), \
                    patch.object(self.app.text, "encode", return_value=[1, 2]) as encode:
                result = dispatch(self.app, line)
                self.assertFalse(result["active"])
                self.assertEqual(result["status"], "completion")
                encode.assert_called_once_with(line.removeprefix("/complete "))

    def test_reject_malformed_before_bank_access(self):
        for line in ("/ask", FIRST[:-1], FIRST + " /forget bird color", SECOND + "?",
                     "/ask What is the color of blue bird?", "/ask Which size does a1 have?",
                     "/ask Which size does café have?", FIRST + "\n" + SECOND, "/ask /query bird color"):
            with self.subTest(line=line), patch.object(self.app, "open_bank", side_effect=AssertionError):
                self.assertEqual(dispatch(self.app, line)["status"], "error")
        with patch.object(self.app.text, "encode", return_value=[2, 3]):
            self.assertIn("single token", dispatch(self.app, SECOND)["reason"])

    def test_console_help_and_case_preservation(self):
        self.assertEqual(canonicalize("/ask What is the Color of Bird?\n"), "/query Bird Color")
        sink = io.StringIO()
        rc = run(self.app, io.StringIO("/help\n" + FIRST + "\n/quit\n"), sink, machine=True)
        self.assertEqual(rc, 0)
        help_row, miss, quit_row = map(json.loads, sink.getvalue().splitlines())
        self.assertIn(USAGE, help_row["text"])
        self.assertEqual((miss["status"], quit_row["status"]), ("abstain", "quit"))
        sink = io.StringIO()
        run(self.app, io.StringIO("/quit\n"), sink, interactive=True)
        self.assertIn(USAGE, sink.getvalue())
