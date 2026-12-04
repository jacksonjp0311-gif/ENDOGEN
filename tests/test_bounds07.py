"""Synthetic, deterministic precision fixtures. No tokenizer or model."""
import json
import math
import unittest
from unittest.mock import patch

import numpy as np

from tools.bounds07 import verify
from tools.precision04 import verify as historical


class Bounds(unittest.TestCase):
    def test_signed_target_identity_and_exact_example(self):
        # p=(1/2,1/2), q=(1/4,3/4). Neither signed excess equals the KL.
        z, b = [0., 0.], [0., math.log(3)]
        for y, want in enumerate((math.log(2), math.log(2/3))):
            row = verify(z, b, y)
            self.assertTrue(row["passed"])
            self.assertAlmostEqual(row["excess"], want, places=13)
            self.assertAlmostEqual(row["kl_pq"] + row["term"], want, places=13)
            self.assertAlmostEqual(row["range"], math.log(3))
            self.assertAlmostEqual(row["kl_bound"], math.log(3)**2/8)
            for k in ("kl_pq", "integral64", "integral128", "tilt_kl"):
                self.assertAlmostEqual(row[k], .5*math.log(4/3), places=13)

    def test_unlabeled_chat_and_common_shift(self):
        for z in ([3.], [-1000., 2., 3.]):
            score = verify(z, np.array(z)+65.)
            self.assertTrue(score["passed"])
            for k in ("before_nll","after_nll","excess","term","target_change"):
                self.assertIsNone(score[k])
            for k in ("range","kl_pq","max_excess","kl_bound","identity_error"):
                self.assertEqual(score[k], 0.)
            self.assertEqual(score, json.loads(json.dumps(score, allow_nan=False)))

    def test_sufficient_not_necessary(self):
        # A ten-nat change to a very unlikely alternative still leaves both
        # KL and even worst-case excess below the quarter-nat level.
        score = verify([0., -30.], [0., -20.], 0)
        self.assertTrue(score["passed"])
        self.assertGreater(score["range"], .25)
        self.assertGreater(score["kl_bound"], .25)
        self.assertLess(score["max_excess"], .25)
        self.assertLess(score["kl_pq"], .25)

    def test_nearly_tight_kl_coefficient(self):
        # log cosh(t) / (2t)^2 -> 1/8, so the uniform constant cannot be reduced.
        t = .001
        score = verify([0.,0.], [-t,t])
        self.assertTrue(score["passed"])
        self.assertAlmostEqual(score["kl_pq"]/score["range"]**2, 1/8, places=6)

    def test_independent_crosscheck_and_all_labels(self):
        rng = np.random.default_rng(705)
        for n in (2, 17, 130):
            z, shift = rng.normal(size=(2,n))
            b = z + shift * 2
            unknown = verify(z, b)
            before = z - np.logaddexp.reduce(z)
            after = b - np.logaddexp.reduce(b)
            self.assertTrue(unknown["passed"])
            self.assertAlmostEqual(unknown["max_excess"], float(max(before-after)))
            self.assertLessEqual(unknown["max_excess"], unknown["range"] + 1e-10)
            self.assertLessEqual(unknown["kl_pq"], unknown["kl_bound"] + 1e-10)
            old, new = historical(z, b, n-1), verify(z, b, np.int64(n-1))
            for k in ("excess","kl_pq","term","target_change","integral64","integral128"):
                self.assertAlmostEqual(old[k],new[k],places=11)
            self.assertEqual(new["identity_error"], unknown["identity_error"])

    def test_rejects_invalid_and_wrong_path(self):
        for z,b,y in (([],[],None), ([1],[1,2],None), ([np.inf],[0],0),
                      ([[0]],[[1]],None), ([0],[np.nan],0), ([0],[2],True),
                      ([0],[1],-1), ([0],[1],1), ([1],[0],0.0)):
            with self.assertRaises(ValueError):
                verify(z,b,y)
        with patch("tools.bounds07._path", return_value=0.):
            self.assertFalse(verify([0,0],[1,0],0)["passed"])
