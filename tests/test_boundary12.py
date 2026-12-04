import math
import unittest

import numpy as np

from tools.boundary12 import compare, event_kl, grouped, measure


class Boundary(unittest.TestCase):
    def test_small_kl_large_target_loss(self):
        p = np.array([.01,.99])
        q = np.array([.001,.999])
        x = measure(np.log(p),np.log(q),0)
        self.assertAlmostEqual(x["excess"], math.log(10))
        self.assertAlmostEqual(x["relative_probability"], .1)
        self.assertLess(x["kl_pq"], .015)
        self.assertAlmostEqual(x["target_binary_kl"], x["kl_pq"])

    def test_constant_target_probability_can_hide_drift(self):
        p, q = np.log([.3,.6,.1]), np.log([.3,.1,.6])
        x = measure(p,q,0)
        self.assertAlmostEqual(x["target_binary_kl"], 0.)
        self.assertGreater(x["kl_pq"], .25)
        self.assertAlmostEqual(x["excess"], 0.)
        self.assertAlmostEqual(event_kl(p,q,np.ones(3,dtype=bool)), 0.)
        self.assertAlmostEqual(event_kl(p,q,np.array([False,True,True])), 0.)

    def test_shift_and_extreme_complement(self):
        x = measure([5,-20],[25,0])
        self.assertNotIn("excess",x)
        self.assertAlmostEqual(x["kl_pq"], 0.)
        self.assertEqual(x["range"],0.)
        x = measure([0,-70],[0,-90],1)
        self.assertAlmostEqual(x["excess"],20.)
        self.assertTrue(math.isfinite(x["target_binary_kl"]))

    def test_weight_histories_before_exponentiating(self):
        rows = [dict(group=g,excess=x) for g,x in [(0,0),(0,2),(1,0),(2,-1)]]
        r = grouped(rows,"excess")
        self.assertEqual(r["mean"],0.)
        self.assertEqual(r["ci95"],[-1.,1.])
        self.assertEqual(r["ratio_ci95"],[math.exp(-1),math.exp(1)])
        self.assertEqual(r["geometric_ratio"],1.)
        self.assertNotIn("ci95",grouped(rows,"excess",True))
        with self.assertRaises(ValueError):
            grouped(rows[:-1],"excess")

    def test_all_token_and_aggregate_bounds(self):
        rng = np.random.default_rng(1200)
        for _ in range(10):
            a,b = rng.normal(size=(2,21))
            x = measure(a,b,7)
            self.assertLessEqual(x["worst_excess"],x["range"])
            self.assertLessEqual(x["kl_pq"],x["kl_upper"])
            self.assertLessEqual(x["target_binary_kl"],x["kl_pq"]+1e-12)
            self.assertLessEqual(x["falling_binary_kl"],x["kl_pq"]+1e-12)
            self.assertAlmostEqual(x["relative_probability"],
                math.exp(b[7]-a[7])*np.exp(a).sum()/np.exp(b).sum())

    def test_invalid_and_tampered_inputs_fail_closed(self):
        for z,b,y in [([1],[1,2],0),([1],[np.inf],0),([1],[1],True),([1],[1],-1)]:
            with self.assertRaises(ValueError):
                measure(z,b,y)
        for changed in ({"loss":1.}, {"x":0.}, {"loss":False}, {"loss":float("nan")}):
            with self.assertRaises(ValueError):
                compare({"loss":0.},changed)
