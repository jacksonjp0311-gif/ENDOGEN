"""Independent primal ridge checks on synthetic CPU vectors, without a model."""

import math
import unittest

import torch

from endogen.bank import BYTES, CAPACITY, OUTPUT, RANK, RIDGE, Bank, solve


def primal(u, v, q):
    """Use a fresh 62 by 62 solve, independent of the stored dual system."""
    x, y, query = u.double(), v.double(), q.double()
    gram = x.T @ x + 0.25 * torch.eye(62, dtype=torch.float64)
    solution = torch.linalg.solve(gram, query)
    return y.T @ (x @ solution), 1.0 - float(query @ solution)


def values(seed, length):
    generator = torch.Generator(device="cpu").manual_seed(seed)
    data = torch.randn(length, 2049, generator=generator)
    data[:, -1] = -1
    data[-1, -1] = 1
    return data


class BankOracleTests(unittest.TestCase):
    def setUp(self):
        self.bank = Bank()
        self.eye = torch.eye(62)
        rng = torch.Generator(device="cpu").manual_seed(213)
        self.addr = torch.nn.functional.normalize(torch.randn(62, 62, generator=rng), dim=1)
        self.active = {}

    def assert_fresh(self):
        """Reconstruct columns from test inputs, never from a bank snapshot."""
        if self.active:
            u = torch.cat([x for x, _ in self.active.values()])
            v = torch.cat([y for _, y in self.active.values()])
        else:
            u, v = torch.empty(0, 62), torch.empty(0, 2049)
        self.assertTrue(torch.equal(self.bank.U, u))
        self.assertTrue(torch.equal(self.bank.V, v))
        self.assertEqual(self.bank.n, len(u))
        self.assertEqual(self.bank.facts, len(self.active))
        self.assertEqual(self.bank.tags.tolist(),
                         [tag for tag, (x, _) in self.active.items() for _ in x])
        self.assertEqual(self.bank.ordinals.tolist(),
                         [p for x, _ in self.active.values() for p in range(len(x))])
        queries = [(tag, q, i, True) for tag, (x, _) in self.active.items()
                   for i, q in enumerate(x)]
        queries.append((-999, self.addr[-1], 0, False))
        for tag, q, i, present in queries:
            y, confidence = primal(u, v, q)
            got, score = solve(self.bank.U, self.bank.V, q)
            torch.testing.assert_close(got, y, rtol=1e-10, atol=1e-10)
            self.assertAlmostEqual(score, confidence, places=10)
            vector, end, cov, member = self.bank.read(tag, q, i)
            torch.testing.assert_close(vector, y[:-1].float(), rtol=1e-6, atol=1e-6)
            self.assertAlmostEqual(end, float(y[-1]), places=10)
            self.assertAlmostEqual(cov, confidence, places=10)
            self.assertEqual(member, present)

    def write(self, tag, x, y):
        self.assertEqual(self.bank.write(tag, x, y), "ok")
        self.active[tag] = (x.clone(), y.clone())
        self.assert_fresh()

    def test_fresh_oracle_after_growth_shrink_revision_and_delete(self):
        self.assert_fresh()
        self.write(10, self.addr[:2], values(1, 2))
        self.write(11, self.addr[4:7], values(2, 3))
        self.write(12, self.addr[7:8], values(3, 1))
        self.write(10, self.addr[:4], values(4, 4))
        self.write(10, self.addr[:1], values(5, 1))
        for i in range(1, 4):
            self.assertFalse(self.bank.read(10, self.addr[i], i)[-1])
        self.write(11, self.addr[4:7], values(6, 3))
        for tag in (11, 10, 12):
            x, _ = self.active.pop(tag)
            self.assertEqual(self.bank.delete(tag, x[0]), "ok")
            self.assert_fresh()
        self.assertEqual(int(self.bank.packed.count_nonzero()), 0)

    def test_equal_weight_conflicts_versus_current_binding(self):
        q = self.addr[0]
        a, b = values(11, 1), values(12, 1)
        before, after = [], []
        for first, second in ((a, b), (b, a)):
            both = torch.cat((first, second))
            old, _ = primal(q.repeat(2, 1), both, q)
            before.append(old)
            self.bank = Bank()
            self.active = {}
            self.write(24, q[None], first)
            self.write(24, q[None], second)
            after.append(self.bank.read(24, q, 0)[0])
            self.assertEqual(self.bank.n, 1)
            self.assertTrue(torch.equal(self.bank.V, second))
        torch.testing.assert_close(*before, atol=1e-10, rtol=1e-10)
        self.assertFalse(torch.allclose(*after))

    def test_capacity_packed_bytes_full_failure_and_replacement(self):
        self.assertEqual((CAPACITY, RANK, OUTPUT, RIDGE), (61, 62, 2049, .25))
        self.assertEqual(BYTES, 515636)
        self.assertEqual(self.bank.packed.untyped_storage().nbytes(), BYTES)
        self.assertEqual(61 * (62 + 2049) * 4, 515084)
        self.assertEqual(BYTES - 515084, 61 * 8 + 61 + 1 + 2)
        self.assertLessEqual(BYTES + 16 + 32 + 1, 515964)
        for i in range(15):
            start = i * 4
            self.assertEqual(self.bank.write(i, self.eye[start:start+4], values(i, 4)), "ok")
        self.assertEqual(self.bank.write(15, self.eye[60:61], values(15, 1)), "ok")
        self.assertEqual((self.bank.n, self.bank.facts), (61, 16))
        full = self.bank.packed.clone()
        for tag, start, length in ((16, 61, 1), (15, 60, 2)):
            self.assertEqual(self.bank.write(tag, self.eye[start:start+length],
                                             values(17, length)), "full")
            self.assertTrue(torch.equal(full, self.bank.packed))
        keep = self.bank.V[:60].clone()
        self.assertEqual(self.bank.write(15, self.eye[60:61], values(25, 1)), "ok")
        self.assertTrue(torch.equal(keep, self.bank.V[:60]))
        self.assertEqual(self.bank.packed.untyped_storage().nbytes(), BYTES)
        self.assertEqual(self.bank.geometry()["rank"], 61)
        self.assertAlmostEqual(self.bank.geometry()["condition"], 1.)
        for q in self.eye:
            y, score = primal(self.bank.U, self.bank.V, q)
            z, cov = solve(self.bank.U, self.bank.V, q)
            torch.testing.assert_close(z, y, atol=1e-10, rtol=1e-10)
            self.assertAlmostEqual(score, cov, places=10)

    def test_reject_collisions_and_invalid_transactions_without_mutation(self):
        self.write(1, self.eye[:2], values(1, 2))
        pristine = self.bank.packed.clone()
        bad_end = values(3, 2)
        bad_end[-1, -1] = -1
        bad_num = values(4, 2)
        bad_num[0, 7] = float("nan")
        cases = [
            (1, self.eye[3:4], values(2, 1), "ambiguous"),  # same tag, wrong address
            (2, self.eye[:1], values(2, 1), "ambiguous"),
            (2, -self.eye[:1], values(2, 1), "ambiguous"),
            (2, self.eye[3:4].repeat(2, 1), values(2, 2), "ambiguous"),
            (2, self.eye[2:4], bad_end, "invalid"),
            (1, self.eye[:2], bad_num, "invalid"),
            (1, self.eye[:2] * 2, values(2, 2), "invalid"),
        ]
        for tag, x, y, status in cases:
            self.assertEqual(self.bank.write(tag, x, y), status)
            self.assertTrue(torch.equal(pristine, self.bank.packed))
        for tag, q, status in ((1, self.eye[2], "ambiguous"), (2, self.eye[0], "ambiguous"),
                               (3, self.eye[3], "missing")):
            self.assertEqual(self.bank.delete(tag, q), status)
            self.assertTrue(torch.equal(pristine, self.bank.packed))

    def test_wrong_stop_sign_does_not_change_structural_membership(self):
        # Interfering singleton facts have nearby addresses and positive end labels.
        # The true first ordinal is nonterminal, despite a positive ridge end score.
        self.write(1, self.eye[:2], values(9, 2))
        for j in range(2, 6):
            x = .99 * self.eye[0] + math.sqrt(1 - .99**2) * self.eye[j]
            self.write(j, x[None], values(j, 1))
        _, end, confidence, member = self.bank.read(1, self.eye[0], 0)
        self.assertTrue(member and confidence > 0 and end > 0)
        self.assertTrue(self.bank.read(1, self.eye[1], 1)[-1])
        self.assertFalse(self.bank.read(1, self.eye[2], 2)[-1])
        for tag, ordinal in ((99, 0), (1, 1)):
            _, _, cov, member = self.bank.read(tag, self.eye[0], ordinal)
            self.assertGreater(cov, 0)
            self.assertFalse(member)
        stats = self.bank.geometry()
        self.assertGreater(stats["collisions"], 0)
        self.assertEqual(stats["exact_collisions"], 0)
        self.assertGreater(stats["condition"], 1.)
        self.assertLessEqual(stats["condition"], 1 + self.bank.n / .25 + 1e-5)

    def test_packed_corruption_blocks_all_operations(self):
        self.write(1, self.eye[:2], values(1, 2))
        self.bank.packed[-1] = 1
        broken = self.bank.packed.clone()
        self.assertFalse(self.bank.read(1, self.eye[0], 0)[-1])
        self.assertEqual(self.bank.write(1, self.eye[:2], values(2, 2)), "corrupt")
        self.assertEqual(self.bank.delete(1, self.eye[0]), "corrupt")
        self.assertTrue(torch.equal(broken, self.bank.packed))
        with self.assertRaises(ValueError):
            self.bank.geometry()
