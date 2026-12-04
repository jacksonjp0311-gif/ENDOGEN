"""Cheap comparison invariants. Full archive verification runs in offline replay."""
import unittest
from tools.paired10 import compare, _pinned


class PairedPreservation(unittest.TestCase):
    def setUp(self):
        self.ref = dict(donor="a"*64, recipient="b"*64, base="c"*64, logits="d"*64,
                        target=22081, excess=.75, kl_pq=.25, passed=True)

    def test_pinned_inputs(self):
        _pinned()

    def test_equal_receipts_are_no_new_effect(self):
        self.assertEqual(compare(self.ref,self.ref),
                         dict(same_logits=True, excess_delta=0., kl_delta=0.))
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            compare(self.ref,dict(self.ref,excess=.1))

    def test_signed_pair_differences(self):
        result = compare(self.ref,dict(self.ref,logits="0"*64,excess=-.5,kl_pq=.75))
        self.assertEqual(result,dict(same_logits=False,excess_delta=-1.25,kl_delta=.5))

    def test_unmatched_receipts_rejected(self):
        for key in ("donor","recipient","base","target"):
            other = 22080 if key == "target" else "f"*64
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Unmatched "+key):
                compare(self.ref,dict(self.ref,**{key:other}))

    def test_incomplete_and_nonfinite_receipts_rejected(self):
        for change in (dict(target=True),dict(base="bad"),dict(kl_pq=-1.),dict(passed=False),
                       dict(excess=float("nan")),dict(kl_pq=float("inf"))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare(self.ref,dict(self.ref,**change))
