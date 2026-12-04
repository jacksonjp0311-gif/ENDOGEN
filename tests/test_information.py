"""Numerical and design checks for the historical first-writer audit."""
import json
import unittest

from tools import information as audit


class InformationTest(unittest.TestCase):
    def test_fano(self):
        self.assertAlmostEqual(audit.fano(1 / 32), 0.)
        self.assertEqual(audit.fano(1), 5.)
        self.assertAlmostEqual(audit.fano(61 / 64), 4.494801190037)
        self.assertAlmostEqual(audit.fano(9 / 64), .156614252899)
        with self.assertRaises(ValueError):
            audit.fano(1.1)

    def test_balance_required(self):
        rows = [dict(cue_id=i) for i in range(32)]
        audit.check_alphabet(rows, range(32))
        rows[-1] = rows[0]
        with self.assertRaises(ValueError):
            audit.check_alphabet(rows, range(32))

    def test_stratified_context_bootstrap(self):
        # Two strata with internally constant but different outcome rates.
        # Pooling first or treating the paired lanes independently fails here.
        self.assertEqual(audit.bootstrap([[0, 0], [2, 2]]), [.5, .5])
        self.assertEqual(audit.bootstrap([[1, 1, 1]]), [.5, .5])
        self.assertEqual(audit.bootstrap([[-2, 2]]), [-1., 1.])

    def test_cached_recount(self):
        receipt = json.loads(audit.CACHE.read_bytes())
        self.assertEqual(receipt["archive_manifest_sha256"], audit.MANIFEST)
        data = receipt["domains"]["unseen"]
        for key, n, correct, flat in (("A", 32, 30, 4), ("B", 32, 31, 5), ("pooled", 64, 61, 9)):
            x = data[key]
            self.assertEqual((x["contexts"], x["distinct_cue_ids"]), (n // 2, n))
            self.assertEqual(x["pooled_direction"]["own"], correct)
            self.assertEqual(x["deposit"]["own"], flat)
            self.assertAlmostEqual(x["pooled_direction"]["fano_plugin_bits"], audit.fano(correct/n))
        self.assertEqual(data["pooled"]["paired_accuracy_gain"]["context_interval95"],
                         [.703125, .90625])
