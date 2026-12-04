"""Offline invariants independent of full-vocabulary generation."""
import math
import unittest

import numpy as np

from tools import replay11 as audit
from tools.parser11 import zero_upper


class QualificationTests(unittest.TestCase):
    def test_inverse_zero_error_bound(self):
        # Exactly 1% at the illustrative sample-size boundary would need rounding up.
        self.assertGreater(zero_upper(298), .01)
        self.assertLess(zero_upper(299), .01)
        self.assertAlmostEqual(zero_upper(3), 1-.05**(1/3))
        self.assertAlmostEqual(zero_upper(60), 1-.05**(1/60))

    def test_no_pooling_dependent_turns(self):
        for n in (0, 2, 15, 21, 78, 1380):
            with self.assertRaises(ValueError):
                audit.paired([0]*n)
        result = audit.paired([0, .01, .26])
        self.assertLess(result["mean"], .25)
        self.assertGreater(result["descriptive95"][1], .25)
        zero = audit.event_cost([dict(active=False, excess=0)]*3)
        self.assertIsNone(zero["conditional_excess"])
        self.assertEqual(zero["observed_contribution"], 0)

    def test_range_is_sufficient_only(self):
        # Independently normalize a small fixture. Penalizing a very rare rival
        # produces a large range with little disturbance to a probable target.
        z = np.array([2., -8., 1.])
        d = np.array([0., -5., 0.])
        p = np.exp(z)/np.exp(z).sum()
        q = np.exp(z+d)/np.exp(z+d).sum()
        kl = sum(a*math.log(a/b) for a,b in zip(p,q))
        for y in range(3):
            s = audit.verify(z, z+d, y)
            self.assertTrue(s["passed"])
            self.assertAlmostEqual(s["range"], 5.)
            self.assertAlmostEqual(s["kl_pq"], kl)
            self.assertAlmostEqual(s["excess"], math.log(p[y]/q[y]))
            self.assertAlmostEqual(s["excess"], kl+float(p@d)-d[y])
            self.assertLessEqual(s["excess"], s["range"])
            self.assertLessEqual(kl, s["range"]**2 / 8)
        self.assertLess(math.log(p[0]/q[0]), .25)
        self.assertGreater(math.log(p[1]/q[1]), .25)
        self.assertIsNone(audit.verify(z, z+d)["excess"])

    def test_missing_handoff_fails(self):
        before = dict(kind="exit", exit_code=0, phase="before", incoming=[], elapsed=1.)
        after = dict(kind="start", phase="after", elapsed=2.)
        images = [dict(bytes=1031449, envelope=str(i)*64) for i in range(3)]
        audit.handoff(before, after, images)
        for invalid in (images[:2], images[:2]+images[:1]):
            with self.assertRaises(ValueError):
                audit.handoff(before, after, invalid)
        with self.assertRaises(ValueError):
            audit.handoff(dict(before, exit_code=1), after, images)
