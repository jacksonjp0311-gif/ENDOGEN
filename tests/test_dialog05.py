"""Functional tests for explicit v0.5 commands, with no live language model."""
import io
import json
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.cli import dispatch, run
from endogen.engine import Session
from endogen.reader import Reader
from test_flow import Fake, Words


DIRECT = "/ask What color is bird?"
POSSESSIVE = "/ask What is bird's color?"


class Console05(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.rt = Fake()
        reader = Reader.__new__(Reader)
        reader.factor = torch.eye(2048)
        self.reopen = lambda stream="alpha": Session(
            self.rt, Words(), tmp.name, stream, reader=reader, tokens=1
        )
        self.app = self.reopen()

    def test_authorized_revision_and_rollback(self):
        self.assertEqual(dispatch(self.app, "/correct bird color red")["status"], "rejected")
        self.assertEqual(dispatch(self.app, "/teach bird color blue blue !\r\n")["status"], "taught")
        saved = self.app.open_bank().dumps()
        self.assertEqual(dispatch(self.app, "/reload")["status"], "context_reset")
        result = dispatch(self.reopen(), DIRECT)
        self.assertEqual(result["text"], "blue blue !")
        self.assertEqual(result["steps"], self.app.execute("/query bird color")["steps"])
        self.assertEqual([d["native_top"] for d in result["ordinals"]], result["tokens"])
        self.assertEqual(dispatch(self.reopen("beta"), DIRECT)["status"], "abstain")
        self.assertEqual(dispatch(self.app, "/correct bird color red")["status"], "replaced")
        self.assertEqual(dispatch(self.reopen(), POSSESSIVE)["text"], "red")
        self.assertEqual(dispatch(self.app, "/rollback")["status"], "rolled_back")
        self.assertEqual(self.reopen().open_bank().dumps(), saved)
        self.assertEqual(dispatch(self.app, "/forget bird color")["status"], "forgotten")
        self.assertEqual(dispatch(self.reopen(), POSSESSIVE)["status"], "abstain")

    def test_malformed_and_ambiguous_inputs_do_not_open_or_mutate(self):
        before = self.app.open_bank().dumps()
        malformed = ["/reload extra", "/ask What is bird's color", "/ask What color is blue bird?",
                     "/correct bird color\nred", "/teach bird color red\r", "/teach bird color red\n\n"]
        malformed.extend("/teach bird"+sep+"color red" for sep in ("\t", "\r", "\n", "\u00a0"))
        ambiguous = [DIRECT + " What color is lake?", "/ask What color is bird or lake?"]
        for command in malformed + ambiguous:
            with self.subTest(command=command), patch.object(self.app, "open_bank", side_effect=AssertionError):
                result = dispatch(self.app, command)
                self.assertEqual(result["status"], "error")
                self.assertEqual(result["diagnostics"]["parse"],
                                 "ambiguous" if command in ambiguous else "unsupported")
                self.assertEqual(result["diagnostics"]["admission"], "skipped")
        self.assertEqual(before, self.app.open_bank().dumps())

    def test_unmarked_questions_and_corrections_are_ordinary_text(self):
        for line in (DIRECT[5:], POSSESSIVE[5:], "Correct bird color red", "/complete " + DIRECT):
            with self.subTest(line=line), patch.object(self.app, "open_bank", side_effect=AssertionError), \
                    patch.object(self.app.text, "encode", return_value=[1, 2]) as encode:
                result = dispatch(self.app, line)
                self.assertEqual(result["diagnostics"]["fallback"], "ordinary")
                self.assertFalse(result["active"])
                encode.assert_called_once_with(line.removeprefix("/complete "))

    def test_human_explanation_and_machine_protocol(self):
        lines = ["/teach bird color red", "/status", DIRECT, "/correct bird color blue",
                 "/reload", "/forget bird color", POSSESSIVE, "/quit"]
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO("\n".join(lines)), sink, explain=True), 0)
        for label in ("Saved the new fact", "Stream holds", "bank top", "native top",
                      "Replaced the existing fact", "reloaded this stream", "Forgot the fact",
                      "No matching fact"):
            self.assertIn(label, sink.getvalue())
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO("/help\n/reload\n/quit\n"), sink,
                             machine=True, explain=True), 0)
        help_row, reset, quit_row = map(json.loads, sink.getvalue().splitlines())
        self.assertIn("/correct", help_row["text"])
        self.assertEqual(reset["status"], "context_reset")
        self.assertEqual(quit_row["status"], "quit")
