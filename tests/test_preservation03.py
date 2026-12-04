import unittest
import numpy as np

from endogen.preservation import decompose, validate_donor
from tools.lab03 import PRIOR, analyze, direct, verify_metrics


class Preservation(unittest.TestCase):
    def test_archived(self):
        report = analyze(PRIOR, archived=True)
        self.assertTrue(report["functional_pass"])
        self.assertEqual(report["scientific"], "HOLD")
        self.assertAlmostEqual(report["forced"]["target_term"], 0.19018360879975504)
        self.assertEqual(report["new_contexts"], 0)
        self.assertTrue(all(g["forced"]["excess"] > .25 for g in report["contexts"]))

    def test_same_top_can_hide_large_drift(self):
        a = direct([1, 0], [7, 0], 1)
        self.assertFalse(a["changed_top"])
        self.assertGreater(decompose(a)["kl"], .25)
        better = direct([1, 0], [7, 0], 0)
        self.assertLess(decompose(better)["excess"], 0)
        self.assertAlmostEqual(a["kl_pq"], better["kl_pq"])
        self.assertAlmostEqual(decompose(direct([1, 0], [18, 17], 1))["kl"], 0)

    def test_local_linear_null_does_not_imply_full_head_preservation(self):
        # An exactly protected row cannot prevent other vocabulary scores moving.
        head = np.eye(2)
        h, d = np.array([1., 0.]), np.array([0., 3.])
        self.assertEqual(head[0] @ d, 0)
        self.assertGreater(direct(head @ h, head @ (h+d), 0)["excess"], .25)

    def test_math_and_corrupt_records(self):
        rng = np.random.default_rng(101)
        for _ in range(12):
            z, q = rng.normal(size=(2, 25))
            a = direct(z, q, 7)
            self.assertLess(abs(decompose(a)["residual"]), 1e-12)
            with self.assertRaises(ValueError):
                decompose(dict(a, target_change=-a["target_change"]))
            with self.assertRaises(ValueError):
                verify_metrics(q, z, 7, a)
        with self.assertRaises(ValueError):
            decompose(dict(a, kl_pq=float("nan")))

    def test_exposure_checks(self):
        good = dict(donor_sha256="a"*64, donor_norm=1, actual_norm=1)
        validate_donor(good, good)
        for bad in (dict(actual_norm=0), dict(actual_norm=.8), dict(donor_sha256="b"*64)):
            with self.assertRaises(ValueError):
                validate_donor(good, dict(good, **bad))
