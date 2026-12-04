"""v0.9 console integration with a real temporary stream and a synthetic head."""
import io
import json
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.console import dispatch, run
from endogen.engine import Session
from endogen.reader import RawReader
from endogen.state import STATE_BYTES
import test_chat06
from test_flow import Fake
from test_scope08 import Words


class Vocabulary(Words):
    # Preserve the fixture's reserved punctuation IDs. Fake has basis rows 0..15.
    words = Words.words + ["snack", "venue"]


class Context(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        rt = Fake()
        reader = RawReader.__new__(RawReader)
        reader.factor = torch.eye(2048)
        self.open = lambda stream: Session(rt, Vocabulary(), tmp.name, stream, reader=reader, tokens=1)
        self.app = self.open("alpha")
        self.turn("/scope on", "scope")

    def turn(self, line, status):
        reply = dispatch(self.app, line)
        self.assertEqual(reply["status"], status, (line, reply))
        return reply

    def read(self, line, intent, expected):
        reply = self.turn(line, "answer")
        self.assertEqual((reply["intent"], reply["text"]), (intent, expected))
        self.assertEqual(reply["source"], "remembered_assertion")
        self.assertEqual(reply["diagnostics"]["expression"], "native")
        self.assertTrue(reply["active"])
        self.assertTrue(all(step["displacement"] > 0 for step in reply["steps"]))
        self.assertEqual([step["stop"] for step in reply["steps"]],
                         [False] * (len(reply["tokens"])-1) + [True])
        return reply

    def test_direct_and_contextual_reads_share_native_prefixes(self):
        self.turn("Remember that my favorite snack is green tea.", "taught")
        self.turn("/reset", "context_reset")
        bank = self.app.open_bank().dumps()
        self.assertEqual(len(bank), STATE_BYTES)
        self.app.rt.seen.clear()
        direct = self.read("What snack do I like best?", "direct", "green tea")
        prefixes = self.app.rt.seen.copy()
        self.assertEqual(len(prefixes), 2)
        self.assertEqual(tuple(prefixes[1]), (*prefixes[0], direct["tokens"][0]))
        self.app.rt.seen.clear()
        contextual = self.read("Suggest a snack I would like.", "contextual", "green tea")
        self.assertEqual(self.app.rt.seen, prefixes)
        self.assertEqual(contextual["tokens"], direct["tokens"])
        self.assertEqual(self.app.open_bank().dumps(), bank)

    def test_revision_and_forgetting_preserve_other_records(self):
        self.turn("Remember that my favorite snack is green tea.", "taught")
        self.turn("Remember that the venue of project sky is red.", "taught")
        self.turn("Remember that the color of project sky is amber.", "taught")
        self.assertEqual(self.turn("/status", "ok")["facts"], 3)
        self.assertEqual(self.turn("Remember that my favorite snack is blue.", "rejected")["reason"],
                         "exists")
        self.turn("Update my favorite snack to cocoa!", "replaced")
        self.turn("/reset", "context_reset")
        self.read("Suggest a snack I would like.", "contextual", "cocoa!")
        self.read("Where should we meet for project sky?", "contextual", "red")
        self.turn("Forget my favorite snack.", "forgotten")
        self.turn("/reload", "context_reset")
        self.assertEqual(self.turn("Suggest a snack I would like.", "abstain")["reason"], "missing")
        self.read("Where should we meet for project sky?", "contextual", "red")
        self.assertEqual(self.turn("/query sky color", "answer")["text"], "amber")
        self.assertEqual(self.turn("/status", "ok")["facts"], 2)

    def test_missing_referent_and_hedges_stop_before_bank_access(self):
        self.turn("Remember that my favorite snack is green tea.", "taught")
        self.turn("Remember that the venue of project sky is red.", "taught")
        self.read("Where should we meet for project sky?", "contextual", "red")
        before = self.app.open_bank().dumps()
        with patch.object(self.app, "open_bank", side_effect=AssertionError), \
                patch.object(self.app.rt, "residuals", side_effect=AssertionError):
            for line in ("Where should we meet?", "Update my favorite snack to cake if available.",
                         "Remember that my favorite snack is maybe cake.", "What is its color?"):
                self.assertEqual(self.turn(line, "error")["diagnostics"]["parse"], "ambiguous", line)
        self.assertEqual(self.app.open_bank().dumps(), before)
        self.read("What snack do I like best?", "direct", "green tea")

    def test_same_subject_and_explicit_chat_never_open_the_bank(self):
        self.turn("Remember that the venue of project sky is red.", "taught")
        before = self.app.open_bank().dumps()
        fixture = test_chat06.ChatBoundary()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.app.rt.base.store = fixture.session.rt.base.store
        with patch.object(self.app, "open_bank", side_effect=AssertionError), \
                patch.object(self.app.text, "encode", return_value=[9419, 0]) as encode:
            for line in ("What is a project plan?", "/chat Where should we meet for project sky?",
                         "/chat Update the venue of project sky to amber."):
                reply = self.turn(line, "completion")
                self.assertFalse(reply["active"])
                self.assertEqual(reply["source"], "frozen_model")
                self.assertEqual(reply["diagnostics"]["parse"], "chat")
                encode.assert_called_with(line.removeprefix("/chat "))
            self.turn("/scope off", "scope")
            for line in ("Suggest a snack I would like.", "Forget the venue of project sky."):
                self.assertEqual(self.turn(line, "completion")["diagnostics"]["parse"], "complete")
        self.assertEqual(before, self.app.open_bank().dumps())

    def test_contextual_stream_boundaries_and_machine_output(self):
        question = "Where should we meet for project sky?"
        self.turn("Remember that the venue of project sky is red.", "taught")
        second = self.open("beta")
        self.assertFalse(dispatch(second, "/scope")["enabled"])
        dispatch(second, "/scope on")
        self.assertEqual(dispatch(second, question)["status"], "abstain")
        self.assertEqual(dispatch(second, "/teach sky venue blue")["status"], "taught")
        output = io.StringIO()
        self.assertEqual(run(second, io.StringIO("/reset\n"+question+"\n"), output, machine=True), 0)
        reset, answer = map(json.loads, output.getvalue().splitlines())
        self.assertEqual(reset["status"], "context_reset")
        self.assertEqual((answer["intent"], answer["source"], answer["text"]),
                         ("contextual", "remembered_assertion", "blue"))
        self.read(question, "contextual", "red")

    def test_visible_contextual_lead_and_replace_only_correction(self):
        change = "Correct the venue of project sky to amber."
        self.assertEqual(self.turn(change, "rejected")["reason"], "missing")
        self.turn("Remember that the venue of project sky is red.", "taught")
        self.turn(change, "replaced")
        self.turn("/reset", "context_reset")
        self.read("What venue did I choose for project sky?", "direct", "amber")
        output = io.StringIO()
        line = "I'm drafting an invitation. Where should we meet for project sky?"
        self.assertEqual(run(self.app, io.StringIO(line+"\n"), output), 0)
        self.assertIn("Suggested meeting place from your saved assertion (unverified)", output.getvalue())
        self.assertIn('"amber"', output.getvalue())
        self.turn("/rollback", "rolled_back")
        self.read(line, "contextual", "red")
