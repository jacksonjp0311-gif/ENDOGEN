"""Stress the persisted active set with synthetic lexical features, never Qwen."""
from math import sqrt
from tempfile import TemporaryDirectory
import unittest

import torch

from endogen.engine import Session
from endogen.persistence import NoRollbackError, OVERHEAD
from endogen.reader import stop_signal
from endogen.relevance import parse
from endogen.state import STATE_BYTES
from test_flow import Fake


class Lexicon:
    keys = tuple("item" + chr(97+i) for i in range(17))
    words = keys + ("color", "red", "blue", "gold", "green")

    def encode(self, text):
        return [100 + self.words.index(word) for word in text.split()]


class ActiveSetContinuity(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.rt, self.text = Fake(), Lexicon()
        # Two nearly parallel key embeddings create real ridge interference.
        rows = self.rt.head_weight
        for i in range(100, 100 + len(self.text.words)):
            rows[i, i] = 1.
        rows[101, 100], rows[101, 101] = 1., .012
        self.open = lambda stream: Session(self.rt, self.text, tmp.name, stream, reader=object())
        self.app = self.open("alpha")
        self.active = {}
        self.keys = self.text.keys

    def change(self, action, key, value):
        result = self.app.execute(f"/{action} {key} color {value}")
        self.assertEqual(result["status"], {"teach":"taught", "replace":"replaced"}[action])
        self.active[key] = self.text.encode(value)

    def query(self, key):
        return parse(f"/query {key} color", self.text).query

    def assert_recomputed(self, blocked=()):
        # Rebuild active addresses from the operation log. No stored column is
        # used to derive the expected values, ridge coefficients or stop labels.
        self.app = self.open("alpha")
        m = self.app.open_bank()
        self.assertEqual(len(m.dumps()), STATE_BYTES)
        self.assertEqual(m.dumps(), self.app.disk.load())
        self.assertEqual(m.bank.packed.numel(), 515636)
        self.assertEqual(STATE_BYTES, 515684)
        self.assertEqual(m.bank.n, sum(map(len, self.active.values())))
        xs, ys, keep, pos = [], [], [], {}
        for key, ids in self.active.items():
            _, k, _, r, _ = self.query(key)
            for p, token in enumerate(ids):
                pos[key, p] = len(xs)
                x = self.rt.head_weight
                xs.append(m.core.address(x[k:k+1], x[r:r+1], p)[0])
                y = torch.zeros(2049)
                y[token] = sqrt(2048)
                y[-1] = 1. if p == len(ids)-1 else -1.
                ys.append(y)
                keep.append(key not in blocked)
        u, v = torch.stack(xs), torch.stack(ys)
        self.assertTrue(torch.equal(m.bank.U, u))
        self.assertTrue(torch.equal(m.bank.V, v))
        self.assertEqual(m.bank.facts, len(self.active))
        self.assertEqual(len(m._blocked()), len(blocked))
        u, v = u.double(), v.double()
        # Compare the reported regularized dual condition to an independent SVD.
        dual = u @ u.T + .25 * torch.eye(len(u), dtype=torch.float64)
        condition = float(torch.linalg.cond(dual))
        self.assertAlmostEqual(m.bank.geometry()["condition"], condition, places=9)
        self.assertLessEqual(condition, 1 + len(u) / .25 + 1e-4)
        a, b = u[keep], v[keep]
        primal = a.T @ a + .25 * torch.eye(62, dtype=torch.float64)
        solution = torch.linalg.solve(primal, u.T)
        expected = (b.T @ (a @ solution)).T
        for key in (self.keys[0], self.keys[1], self.keys[15]):
            q = self.query(key)
            for p in range(4):
                vector, signed, confidence, member, reason = m.read(q, p)
                if key in blocked or (key, p) not in pos:
                    self.assertFalse(member)
                    self.assertEqual(reason, "quarantined" if key in blocked else "missing")
                    continue
                i = pos[key, p]
                self.assertTrue(member and confidence > 0 and reason == "ok")
                torch.testing.assert_close(vector, expected[i, :-1].float(), rtol=1e-6, atol=1e-6)
                self.assertAlmostEqual(signed, float(expected[i, -1]), places=9)
                self.assertAlmostEqual(confidence, 1-float(u[i] @ solution[:, i]), places=9)
                self.assertEqual(stop_signal(m, q, p, member, signed) > 0,
                                 p == len(self.active[key])-1)

    def test_full_rejected_growth_quarantine_and_recovery(self):
        for key in self.keys[:15]:
            self.change("teach", key, "red blue blue green")
        last = self.keys[15]
        self.change("teach", last, "gold")
        self.assert_recomputed()
        before = self.app.open_bank()
        self.assertGreater(before.bank.geometry()["max_abs_cosine"], .99)
        self.assertEqual(before.bank.n, 61)
        self.assertEqual(self.app.disk.footprint(), OVERHEAD + 2*STATE_BYTES)
        other = self.open("beta")
        empty = other.disk.load()
        # A new binding cannot displace a fact, or even affect quarantine.
        rejected = self.app.execute(f"/teach {self.keys[16]} color gold")
        self.assertEqual((rejected["status"], rejected["reason"]), ("rejected", "full"))
        self.assertEqual(self.app.disk.load(), before.dumps())
        # A rejected correction suppresses stale data without touching ridge bytes.
        rejected = self.app.execute(f"/replace {last} color red red")
        self.assertEqual((rejected["reason"], rejected["quarantine_changed"]), ("full", True))
        self.assertTrue(torch.equal(self.app.open_bank().bank.packed, before.bank.packed))
        self.assert_recomputed(blocked=(last,))
        self.assertEqual(self.app.execute("/reset")["slots"], 61)
        self.assertEqual(self.app.execute(f"/query {last} color")["status"], "abstain")
        # Compaction must move the suppression bit to the new location.
        removed = self.keys[1]
        self.assertEqual(self.app.execute(f"/forget {removed} color")["status"], "forgotten")
        del self.active[removed]
        with self.assertRaises(NoRollbackError):
            self.app.execute("/rollback")
        self.assert_recomputed(blocked=(last,))
        for value in ("gold gold gold gold", "red", "green blue", "red green red"):
            self.change("replace", last, value)
            self.assert_recomputed()
        self.assertEqual(self.app.execute("/rollback")["status"], "rolled_back")
        self.active[last] = self.text.encode("green blue")
        self.assert_recomputed()
        self.assertEqual(self.open("beta").disk.load(), empty)
        self.assertEqual(other.open_bank().bank.n, 0)
