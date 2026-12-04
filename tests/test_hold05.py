"""Incomplete measurements cannot be promoted to a complete panel."""
from copy import deepcopy
import json
import unittest

from tools import hold05
from tools import replay05 as full


class InterruptedSmoke(unittest.TestCase):
    def setUp(self):
        self.rows = list(map(json.loads, (full.CURRENT/"trace.jsonl").read_bytes().splitlines()))
        self.resource = json.loads((full.CURRENT/"resource.json").read_bytes())
        self.chat = next(r for r in self.rows if r["kind"] == "chat")

    def test_closed_worker_required(self):
        with self.assertRaisesRegex(ValueError, "Incomplete worker"):
            full.recount(full.CURRENT)
        with self.assertRaisesRegex(ValueError, "Incomplete paired panel"):
            full.streams(self.rows[8:])

    def test_empty_chat_is_not_agreement(self):
        hold05.timeout(self.chat)
        for field, value in (("status", "completion"), ("tokens", []), ("active", True)):
            row = deepcopy(self.chat)
            row["reply"][field] = value
            with self.assertRaises(ValueError):
                hold05.timeout(row)

    def test_reject_changed_stream_prefix(self):
        self.rows[-1]["after"] = "0"*64
        with self.assertRaisesRegex(ValueError, "Unexpected mutation"):
            hold05.observed(self.rows, self.resource)

    def test_do_not_infer_second_stream_answers(self):
        self.rows.append(deepcopy(self.rows[23]))
        with self.assertRaisesRegex(ValueError, "Archive mismatch"):
            hold05.observed(self.rows, self.resource)
