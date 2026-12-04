"""Negative checks on the offline audit. Synthetic receipts only."""
import unittest

from tools.replay08 import QUERY, check_prefix, check_route, paired


class Audit(unittest.TestCase):
    def test_attribution_is_mandatory(self):
        row = dict(reply=dict(tokens=[4], source="remembered_assertion"), observations=1, forwards=1)
        check_route(row, "initial")
        with self.assertRaisesRegex(ValueError, "provenance"):
            check_route(row, "related")
        row["reply"]["source"] = "frozen_model"
        check_route(row, "related")
        with self.assertRaisesRegex(ValueError, "provenance"):
            check_route(row, "latest")

    def test_no_exposure_on_clarification(self):
        row = dict(reply={}, observations=0, forwards=0)
        check_route(row, "ambiguous")
        row["forwards"] = 1
        with self.assertRaisesRegex(ValueError, "forward"):
            check_route(row, "ambiguous")

    def test_reject_non_generated_prefix(self):
        read = dict(prefix=QUERY[0]+[13])
        check_prefix(0, read, [13,14], 1)
        for g, tokens, i in ((0,[8,14],1), (1,[13,14],1), (0,[13,14],0)):
            with self.assertRaisesRegex(ValueError, "prefix"):
                check_prefix(g, read, tokens, i)

    def test_stream_weights(self):
        result = paired([-2, 3])
        self.assertEqual(result["descriptive95"], [-2, 3])
        self.assertEqual(result["mean"], .5)
        with self.assertRaises(ValueError):
            paired([1, 1, 1, 1])
