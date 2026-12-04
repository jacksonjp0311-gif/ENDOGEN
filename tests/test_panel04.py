"""Analytic limits and mechanical checks, with no evaluation labels in the reader."""
import math
import unittest

from endogen.ask import canonicalize
from tools.smoke04 import ask, CASES, GROUPS, PROSE
from tools.precision04 import verify


class Panel(unittest.TestCase):
    def test_disjoint_and_explicit(self):
        self.assertEqual(len({g[i] for g in GROUPS for i in (0, 2)}), 4)
        self.assertEqual(len(set(PROSE)), 4)
        for g, row in enumerate(GROUPS):
            for j, case in enumerate(CASES):
                key = row[2*(j % 2)]
                command = ask(key, (g+j) % 2)
                self.assertEqual(canonicalize(command), "/query " + key + " color")
                self.assertEqual(canonicalize(command[5:]), command[5:])

    def test_identical_recipient_obstruction(self):
        # If the two-class recall winner displaces an ordinary target of mass .8,
        # q_target < .5 forces loss strictly above log(1.6), even near the tie.
        self.assertGreater(math.log(1.6), 0.25)
        for margin in (1e-8, 0.2, 5.0):
            r = verify([math.log(4), 0.], [0., margin], 0)
            self.assertTrue(r["passed"])
            self.assertGreater(r["excess"], math.log(1.6))
        # Different recipients can accommodate the same displacement.
        good = verify([8., 0.], [8., 2.], 0)
        self.assertLess(good["excess"], .25)
        self.assertTrue(verify([1., 0.], [1., 2.], 1)["changed_top"])
