"""Prospective precision policy. Only small deterministic numerical fixtures."""
import json
from math import log
import unittest

import numpy as np

from tools.precision04 import INTEGRAL_TOL, SCALAR_TOL, verify


class PrecisionPolicy(unittest.TestCase):
    def test_analytic_distribution_and_target(self):
        # Uniform p, q=(1,4,2)/7, so KL=ln(7/6) and first target term=ln(2).
        a = verify([0., 0., 0.], np.log([2., 8., 4.]), 0)
        self.assertTrue(a["passed"])
        self.assertAlmostEqual(a["term"], log(2), places=12)
        self.assertAlmostEqual(a["excess"], log(7/3), places=12)
        for key in ("tilt_kl", "kl_pq", "integral64", "integral128"):
            self.assertAlmostEqual(a[key], log(7/6), places=12)
        self.assertEqual(a, json.loads(json.dumps(a, allow_nan=False)))

    def test_target_changes_preserve_kl_and_path(self):
        a, b = [verify([1, 0], [7, 0], y) for y in (0, 1)]
        self.assertFalse(a["changed_top"])
        self.assertTrue(a["passed"] and b["passed"])
        self.assertLess(a["excess"], 0)
        self.assertGreater(b["excess"], 0)
        self.assertGreater(a["kl_pq"], .25)
        for key in ("tilt_kl", "kl_pq", "integral64", "integral128"):
            self.assertEqual(a[key], b[key])

    def test_common_shift_and_stability(self):
        z = np.array([-800., 0., 1.])
        a = verify(z, z + 70., np.int32(1))
        self.assertTrue(a["passed"])
        self.assertLessEqual(abs(a["kl_pq"]), SCALAR_TOL)
        self.assertEqual(a["integral128"], 0.)
        with self.assertRaises(ValueError):
            verify(z, [0., 1., np.inf], 1)
        for y in (-1, 3, 0.5, True):
            with self.assertRaises(ValueError):
                verify(z, z, y)
        with self.assertRaises(ValueError):
            verify(z, z[:-1], 0)

    def test_quadrature_must_fail_on_a_sharp_transition(self):
        # A very narrow mode crossing falls between the nodes of both fixed rules.
        a = verify([0., -1000.], [-1000., 0.], 0)
        self.assertFalse(a["passed"])
        self.assertAlmostEqual(a["kl_pq"], 1000.)
        self.assertLessEqual(a["tilt_error"], SCALAR_TOL)
        self.assertGreater(a["error64"], INTEGRAL_TOL)
        self.assertGreater(a["error128"], INTEGRAL_TOL)
