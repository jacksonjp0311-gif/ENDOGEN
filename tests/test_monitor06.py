"""Synthetic resource checks. No model, inference or network access."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import monitor06 as m

try:
    import psutil
except ImportError:
    psutil = None


class Timing(unittest.TestCase):
    def test_backward_correction_cannot_refund_elapsed_time(self):
        r = dict(monotonic_seconds=0, clock_seconds=0, wall_seconds=0, anomalies=[],
                 max_poll_gap_seconds=0, max_clock_skew_seconds=0, ac_online=True,
                 peak_tree_rss_bytes=0)
        m._elapsed(r, 100, 900, 110, 920)
        self.assertEqual(r["wall_seconds"], 20)
        self.assertEqual(r["anomalies"], ["poll_gap", "clock_divergence"])
        m._elapsed(r, 100, 900, 111, 905)
        self.assertEqual(r["wall_seconds"], 20)
        m._elapsed(r, 100, 900, 700, 950)
        self.assertEqual(m._limit(r), "time_limit")
        m._elapsed(r, 100, 900, 701, 1502)
        self.assertEqual(r["wall_seconds"], 602)

    def test_failed_atomic_update_keeps_last_complete_snapshot(self):
        with TemporaryDirectory() as root:
            p = Path(root) / "resource.partial.json"
            m._write(p, {"samples": 5})
            with patch.object(m.os, "replace", side_effect=OSError):
                with self.assertRaises(OSError):
                    m._write(p, {"samples": 7})
            self.assertEqual(json.loads(p.read_bytes()), {"samples": 5})


@unittest.skipIf(psutil is None, "Use the supervisor interpreter with psutil")
class Supervisor(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def read(self, name="resource.json"):
        return json.loads((self.root / name).read_bytes())

    def test_preflight_declines_unknown_power_and_low_ram(self):
        with patch.object(subprocess, "Popen") as spawn:
            for i, (power, memory, reason) in enumerate((
                    (False, m.PREFLIGHT, "ac_unavailable"),
                    (None, m.PREFLIGHT, "ac_unavailable"),
                    (True, m.PREFLIGHT - 1, "ram_preflight"))):
                folder = self.root / str(i)
                folder.mkdir()
                with patch.object(m, "_host", return_value=(power, memory)):
                    self.assertEqual(m.supervise(["unused"], folder, {}), 1)
                    item = json.loads((folder / "resource.json").read_bytes())
                    self.assertEqual(item["reason"], reason)
                    self.assertIsNone(item["exit_code"])
            spawn.assert_not_called()

    def test_own_worker_stops_on_ac_loss_and_memory_excess(self):
        for i, (host, rss, reason) in enumerate(((False, 100, "ac_unavailable"),
                                               (True, m.MEMORY + 1, "memory_limit"))):
            folder = self.root / str(i)
            folder.mkdir()
            with patch.object(m, "_host", side_effect=[(True, m.PREFLIGHT), (host, m.PREFLIGHT)]), \
                    patch.object(m, "_tree", return_value=rss):
                code = m.supervise([sys.executable, "-c", "import time; time.sleep(5)"], folder, os.environ)
            item = json.loads((folder / "resource.json").read_bytes())
            self.assertEqual((code, item["reason"]), (1, reason))
            self.assertNotEqual(item["exit_code"], 0)
            self.assertTrue(item["closed"])

    def test_live_dummy_and_no_reuse(self):
        code = ("import os,time; "
                "a=float(os.environ['ENDOGEN_START_MONOTONIC']); "
                "b=float(os.environ['ENDOGEN_DEADLINE_MONOTONIC']); "
                "assert a <= time.monotonic() < b and abs(b-a-590)<1e-5; "
                "time.sleep(.4)")
        with patch.object(m, "_host", return_value=(True, m.PREFLIGHT)), \
                patch.object(m, "INTERVAL", .05), patch.object(m, "POLL", .025):
            self.assertEqual(m.supervise([sys.executable, "-c", code], self.root, os.environ), 0)
        final, partial = self.read(), self.read("resource.partial.json")
        self.assertFalse(partial["closed"])
        self.assertTrue(final["closed"])
        self.assertEqual((final["reason"], final["exit_code"]), ("exit", 0))
        self.assertGreater(partial["peak_tree_rss_bytes"], 0)
        self.assertGreater(partial["samples"], 1)
        self.assertEqual(final["checkpoints"][:-1], partial["checkpoints"])
        self.assertLessEqual(partial["sampled_cpu_seconds"], final["sampled_cpu_seconds"])
        self.assertNotIn("pid", json.dumps(final).lower())
        self.assertNotIn(str(self.root), json.dumps(final))
        with self.assertRaises(FileExistsError):
            m.supervise(["unused"], self.root, os.environ)
        self.assertEqual(final, self.read())

    def test_launch_failure_leaves_sanitized_error(self):
        with patch.object(m, "_host", return_value=(True, m.PREFLIGHT)), \
                patch.object(subprocess, "Popen", side_effect=OSError("private details")):
            with self.assertRaises(OSError):
                m.supervise(["unused"], self.root, {})
        final = self.read()
        self.assertEqual((final["reason"], final["error_type"]), ("monitor_error", "OSError"))
        self.assertNotIn("private details", str(final))
