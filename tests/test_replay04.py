"""Reject wrong questions, state mutations and invalid replay pairings."""
import json
import unittest

from tools.replay04 import CURRENT, streams, recall, distributions, reference


class Replay04(unittest.TestCase):
    def setUp(self):
        self.rows = list(map(json.loads, (CURRENT/"trace.jsonl").read_bytes().splitlines()))
        self.stream = self.rows[8:-1]

    def test_continuity(self):
        streams(self.stream)
        next(row for row in self.stream if row["kind"] == "recall")["mid"] = "altered"
        with self.assertRaises(ValueError):
            streams(self.stream)

    def test_wrong_key(self):
        r = next(row for row in self.stream if row["kind"] == "recall")
        r["query"][1] += 1
        with self.assertRaises(ValueError):
            recall(self.stream)

    def test_failed_parity_is_visible(self):
        r = next(row for row in self.stream if row["kind"] == "recall")
        r["baseline"]["tokens"][0] += 1
        self.assertFalse(recall(self.stream)[0]["paired"])

    def test_reject_switched_donor_and_zero_exposure(self):
        self.rows[2]["actual"] = 0
        with self.assertRaises(ValueError):
            reference(self.rows)
        r = next(row for row in self.stream if row["kind"] == "prose")
        r["probes"][0]["donor"] = r["probes"][1]["donor"]
        with self.assertRaisesRegex(ValueError, "Forced source"):
            distributions(CURRENT, self.stream)
