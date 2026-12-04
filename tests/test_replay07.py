"""Replay must reject false matches without a live decoder."""
from copy import deepcopy
import unittest

import numpy as np

from tools.replay07 import parity, verify


class StepParity(unittest.TestCase):
    def setUp(self):
        self.reply = dict(status="completion", active=False, tokens=[1,2],text="A", diagnostics=dict(
            parse="chat", address="skipped", admission="skipped", retrieval="skipped",
            expression="untouched", stopping="completion_limit_or_end", fallback="ordinary"))
        self.reply["tokens"] = [1,248046]
        self.vec = np.zeros(248320, dtype=np.float32)
        self.vec[248046] = 1
        self.get = {"a":np.array([0.,1.]), "b":self.vec}.__getitem__
        steps = [dict(base=k, live=k, applied=0, max_error=0.) for k in ("a","b")]
        self.control = dict(prefix=[10], tokens=[1,248046], pairs=steps, text="A",
                            stop="end", inputs=[[10],[10,1]])

    def test_full_trace_is_required(self):
        self.assertEqual(len(parity(self.control, self.reply, [10], True, self.get)), 2)
        for field, value in (("text","B"),("stop","limit"),("inputs",[[10],[10,0]]),
                             ("pairs",[]),("prefix",[20]),("tokens",[])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                parity(dict(self.control, **{field:value}), self.reply, [10], True, self.get)

    def test_false_activation_rejected(self):
        c = deepcopy(self.control)
        c["pairs"][0]["applied"] = .001
        with self.assertRaises(ValueError):
            parity(c,self.reply,[10],True,self.get)
        with self.assertRaises(ValueError):
            parity(self.control,dict(self.reply,active=True),[10],True,self.get)

    def test_chat_is_unlabeled(self):
        z = np.array([0.,1.,-1.])
        a = verify(z,-z)
        self.assertTrue(a["passed"])
        self.assertIsNone(a["excess"])
        self.assertGreater(a["kl_pq"],0.)
        self.assertEqual(a["range"],4.)
