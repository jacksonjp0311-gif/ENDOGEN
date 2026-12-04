"""Exercise real console, persistence and retrieval with a deterministic synthetic head."""
import io
import json
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.console import dispatch, run
from endogen.engine import Session
from endogen.reader import RawReader
from endogen.scope08 import translate
from endogen.stages import STAGES
from endogen.state import STATE_BYTES
from test_flow import Fake
import test_chat06


class Words:
    end = set()
    words = "favorite drink green tea sky color red amber ! cocoa comma blue period".split()

    def encode(self, text):
        return [self.words.index(w) + 1 for w in text.replace("!", " !").split()]

    def decode(self, ids):
        return " ".join(self.words[i-1] for i in ids).replace(" !", "!")


class Scope(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        rt = Fake()
        reader = RawReader.__new__(RawReader)
        reader.factor = torch.eye(2048)
        self.open = lambda stream: Session(rt, Words(), tmp.name, stream, reader=reader, tokens=1)
        self.app = self.open("alpha")

    def turn(self, line, status):
        out = dispatch(self.app, line)
        self.assertEqual(out["status"], status, out)
        self.assertEqual(tuple(out["diagnostics"]), STAGES)
        return out

    def test_authorized_revision_after_reset_reopen_and_delete(self):
        self.assertFalse(self.turn("/scope", "scope")["enabled"])
        self.assertTrue(self.turn("/scope on", "scope")["enabled"])
        self.assertEqual(self.turn("Update my favorite drink to tea.", "rejected")["reason"], "missing")
        self.turn("Remember that my favorite drink is green tea.", "taught")
        original = self.app.open_bank().dumps()
        self.assertEqual(len(original), STATE_BYTES)
        self.turn("/reset", "context_reset")
        for query in ("What is my favorite drink?", "Which drink do I prefer?", "/query favorite drink"):
            result = self.turn(query, "answer")
            self.assertEqual(result["text"], "green tea")
            self.assertEqual(result["source"], "remembered_assertion")
            self.assertEqual([s["stop"] for s in result["steps"]], [False, True])
        self.assertEqual(self.turn("Remember that my favorite drink is cocoa.", "rejected")["reason"],
                         "exists")
        self.assertEqual(original, self.app.open_bank().dumps())
        self.turn("Update my favorite drink to cocoa!", "replaced")
        self.turn("/reset", "context_reset")
        self.assertEqual(self.turn("What's my favorite drink?", "answer")["text"], "cocoa!")
        self.turn("/rollback", "rolled_back")
        self.assertEqual(original, self.app.open_bank().dumps())
        self.app = self.open("alpha")
        self.assertFalse(self.turn("/scope", "scope")["enabled"])
        self.turn("/scope on", "scope")
        self.assertEqual(self.turn("What did I save as my favorite drink?", "answer")["text"], "green tea")
        self.turn("Forget my favorite drink.", "forgotten")
        self.turn("/reload", "context_reset")
        self.turn("What is my favorite drink?", "abstain")
        self.turn("/rollback", "error")

    def test_project_namespace_and_stream_isolation(self):
        self.turn("/scope on", "scope")
        self.turn("Remember that the color of project Sky is red red.", "taught")
        self.turn("Remember that my favorite color is blue.", "taught")
        self.assertEqual(self.turn("What color did I save for project sky?", "answer")["text"], "red red")
        second = self.open("beta")
        self.assertFalse(dispatch(second, "/scope")["enabled"])
        dispatch(second, "/scope on")
        self.assertEqual(dispatch(second, "What is the color of project sky?")["status"], "abstain")
        self.turn("Update the color of project sky to amber!", "replaced")
        self.assertEqual(self.turn("What is project sky's color?", "answer")["text"], "amber!")
        self.turn("Forget the color of project sky.", "forgotten")
        self.turn("What is the color of project sky?", "abstain")
        self.assertEqual(self.turn("What is my favorite color?", "answer")["text"], "blue")
        self.assertFalse(self.turn("/scope off", "scope")["enabled"])
        self.assertEqual(self.turn("/query favorite color", "answer")["source"], "remembered_assertion")

    def test_clarification_and_invalid_input_never_open_bank_or_fall_through(self):
        with patch.object(self.app, "open_bank", side_effect=AssertionError), \
                patch("endogen.cli.single_turn", side_effect=AssertionError):
            for line in ("/scope on\n/forget x y", "/scope on\t", "/scope oN", "/scope on extra"):
                self.turn(line, "error")
                self.assertFalse(self.turn("/scope", "scope")["enabled"])
            self.turn("/scope on\r\n", "scope")
            for line in ("What is my favorite?", "What is its color?", "What color do I prefer or like?",
                         "What color did I save for project it?", "What is the color of project favorite?",
                         "Remember that the color of project this is blue.", "Forget my favorite it.",
                         "Remember that my favorite drink is tea or cocoa.", "Update it to blue.",
                         "My favorite drink is tea.", "Forget my favorite drink and color."):
                self.assertEqual(self.turn(line, "error")["diagnostics"]["parse"], "ambiguous", line)
            for line in ("/scope off\n/forget x y", "Forget my favorite drink.\t",
                         "Update my favorite drink to tea.\n/reset", "/unknown", "/scope off now",
                         "Remember that my favorite drink is tea tea tea tea tea."):
                self.turn(line, "error")
                self.assertTrue(self.turn("/scope", "scope")["enabled"])
        self.turn("What is my favorite drink?", "abstain")

    def test_general_questions_and_explicit_chat_bypass_memory(self):
        directive = "Remember that my favorite drink is tea."
        self.assertEqual(translate(directive, False), directive)
        self.assertEqual(translate("/chat " + directive, True), "/chat " + directive)
        self.assertEqual(translate("Update my favorite drink to tea...", True),
                         "/replace favorite drink tea...")
        self.turn("/scope on", "scope")
        self.turn("Remember that the color of project sky is red.", "taught")
        observer = object()
        with patch.object(self.app, "open_bank", side_effect=AssertionError), \
                patch("endogen.cli.single_turn", return_value={"status": "completion"}) as chat:
            for line in ("What color is the daytime sky? One word.", "Name one musical instrument.",
                         "/chat " + directive, "/chat What is my favorite drink?"):
                result = dispatch(self.app, line, observer)
                self.assertEqual(result["source"], "frozen_model")
                chat.assert_called_once_with(self.app, line.removeprefix("/chat "), observer)
                chat.reset_mock()
            self.turn("/scope off", "scope")
            self.assertEqual(self.turn("green tea", "completion")["diagnostics"]["parse"], "complete")
        self.assertEqual(self.turn("/status", "ok")["facts"], 1)

    def test_unmarked_chat_has_same_framing_and_52_token_limit(self):
        chat = test_chat06.ChatBoundary()
        chat.setUp()
        self.addCleanup(chat.doCleanups)
        session = chat.session
        dispatch(session, "/scope on")
        session.text.encode.return_value = [27] * 52
        for prefix in ("", "/chat "):
            self.assertEqual(dispatch(session, prefix + "Hello!")["status"], "completion")
        calls = session._complete.call_args_list
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0], calls[1])
        session.text.encode.return_value = [27] * 53
        self.assertEqual(dispatch(session, "Hello!")["status"], "error")
        self.assertEqual(session._complete.call_count, 2)
        session.open_bank.assert_not_called()

    def test_json_and_human_output_attribute_answers(self):
        lines = "/scope on\nRemember that my favorite drink is tea.\nWhat drink do I prefer?\n"
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO(lines), sink, machine=True), 0)
        records = list(map(json.loads, sink.getvalue().splitlines()))
        self.assertEqual(records[2]["source"], "remembered_assertion")
        self.assertEqual(records[2]["text"], "tea")
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO("What is its color?\n/query favorite drink\n/quit\n"),
                             sink, interactive=True, explain=True), 0)
        self.assertIn("Please clarify.", sink.getvalue())
        self.assertIn('Saved in this stream (unverified)  "tea"', sink.getvalue())
        self.assertIn("endogen [scope on]>", sink.getvalue())
