"""Authorization and clarification at the interactive console. No model assets."""
import io
import json
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.cli import _canonical, dispatch, run
from endogen.engine import Session
from endogen.reader import Reader
from endogen.stages import STAGES
from test_flow import Fake, Words


POLITE = "/ask Can you tell me the color of bird?"
SHORT = "/ask What's the color of bird?"


class Requests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.rt = Fake()
        reader = Reader.__new__(Reader)
        reader.factor = torch.eye(2048)
        self.open = lambda stream="alpha": Session(
            self.rt, Words(), tmp.name, stream, reader=reader, tokens=1)
        self.app = self.open()

    def test_clarification_precedes_any_access_and_never_queues_a_write(self):
        requests = {
            "incomplete": ["/revise bird color =", "/revise bird color blue",
                           "/correct bird color", "/replace bird", "/teach",
                           "/query bird", "/forget bird"],
            "ambiguous": ["/ask What color is bird, lake?",
                          "/ask Can you tell me the color of bird or lake?",
                          "/ask What's the color of bird/lake?", SHORT + " " + POLITE],
            "unsupported": [SHORT + "?", POLITE + " extra", "/ask What color is bird??",
                            "/ask What\tcolor is bird?", "/revise bird\tcolor = red",
                            "/revise bird color = red\n/forget bird color"],
        }
        with patch.object(self.app, "open_bank", side_effect=AssertionError), \
                patch.object(self.app, "_complete", side_effect=AssertionError), \
                patch.object(self.app, "execute", side_effect=AssertionError):
            for status, commands in requests.items():
                for line in commands:
                    with self.subTest(line=line):
                        result = dispatch(self.app, line)
                        self.assertEqual(result["status"], "error")
                        self.assertEqual(result["diagnostics"],
                                         dict(dict.fromkeys(STAGES, "skipped"), parse=status))
        self.assertEqual(dispatch(self.app, "blue")["diagnostics"]["fallback"], "ordinary")
        self.assertEqual(dispatch(self.open(), POLITE)["status"], "abstain")

    def test_matched_reads_and_reversible_correction(self):
        write = "/revise bird color = blue blue !"
        self.assertEqual(dispatch(self.app, write)["status"], "rejected")
        self.assertEqual(dispatch(self.app, "/teach bird color red")["status"], "taught")
        saved = self.app.open_bank().dumps()
        self.assertEqual(dispatch(self.app, write)["status"], "replaced")
        self.assertEqual(dispatch(self.app, "/reload")["status"], "context_reset")
        image = self.open().open_bank().dumps()
        control = dispatch(self.open(), "/query bird color")
        self.assertEqual(control["text"], "blue blue !")
        for question in (SHORT, POLITE, "/ask   What  color is bird?",
                         "/ask  Can you tell me  the color of bird?\r\n"):
            with self.subTest(question=question):
                actual = dispatch(self.open(), question)
                for key in ("tokens", "steps", "ordinals", "diagnostics"):
                    self.assertEqual(actual[key], control[key])
                stages = actual["diagnostics"]
                self.assertEqual((stages["retrieval"], stages["expression"], stages["stopping"]),
                                 ("solved", "native", "structural"))
                self.assertEqual(image, self.app.open_bank().dumps())
        self.assertEqual(dispatch(self.open("beta"), POLITE)["status"], "abstain")
        self.assertEqual(dispatch(self.app, "/rollback")["status"], "rolled_back")
        self.assertEqual(self.open().open_bank().dumps(), saved)
        self.assertEqual(dispatch(self.app, "/forget bird color")["status"], "forgotten")
        self.assertEqual(dispatch(self.open(), SHORT)["status"], "abstain")

    def test_command_payloads_remain_data(self):
        for line in (POLITE[5:], SHORT[5:], "Please revise bird color to blue.",
                     "/complete /revise bird color = blue", "/complete " + POLITE):
            with self.subTest(line=line), patch.object(self.app, "open_bank", side_effect=AssertionError), \
                    patch.object(self.app.text, "encode", return_value=[1]) as encode:
                r = dispatch(self.app, line)
                self.assertEqual(r["diagnostics"]["fallback"], "ordinary")
                self.assertFalse(r["active"])
                encode.assert_called_once_with(line.removeprefix("/complete "))
        with patch("endogen.cli.single_turn", return_value={"status": "completion"}) as chat:
            dispatch(self.app, "/chat /revise bird color = blue")
            chat.assert_called_once_with(self.app, "/revise bird color = blue", None)

    def test_spacing_scope_and_literal_conjunction_names(self):
        self.assertEqual(_canonical("/correct word text to  blue"), "/replace word text to  blue")
        self.assertEqual(_canonical("/revise word text = to  blue"), "/replace word text to  blue")
        self.assertEqual(_canonical("/ask What's the Color of And?"), "/query And Color")
        self.assertEqual(_canonical("/ask What is the color of or?"), "/query or color")
        self.assertEqual(_canonical("/ask What  color is and?"), "/query and color")
        for line in ("Hi  there", "/chat Hi  there", "/teach word text blue  blue"):
            self.assertEqual(_canonical(line), line)

    def test_interactive_help_and_explicit_incomplete_response(self):
        lines = "/help\n/revise bird color =\n/ask What color is bird, lake?\n/quit\n"
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO(lines), sink, machine=True), 1)
        help_row, revision, question, _ = map(json.loads, sink.getvalue().splitlines())
        self.assertIn("/revise KEY RELATION = VALUE", help_row["text"])
        self.assertIn("/ask What's the RELATION of KEY?", help_row["text"])
        self.assertEqual(revision["diagnostics"]["parse"], "incomplete")
        self.assertIn("/query KEY RELATION", question["reason"])
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO(lines), sink, interactive=True), 0)
        self.assertIn("Incomplete request", sink.getvalue())
        self.assertIn("Ambiguous question", sink.getvalue())
