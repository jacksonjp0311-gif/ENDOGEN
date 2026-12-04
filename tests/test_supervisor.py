"""Local resource-monitor fixture. No model, downloads or remote operations."""
import subprocess
import sys
import time
import unittest

from tools.smoke import monitor

try:
    import psutil
except ImportError:
    psutil = None


@unittest.skipIf(psutil is None, "Run this test with the supervisor Python and psutil")
class MonitorTest(unittest.TestCase):
    def test_redirected_child_trips_memory_limit(self):
        child = "import time; held=bytearray(80*1024**2); time.sleep(6)"
        wrapper = f"import subprocess,sys; subprocess.run([sys.executable,'-c',{child!r}])"
        start = time.monotonic()
        proc = subprocess.Popen([sys.executable, "-c", wrapper])
        result = monitor(proc,start,5,64*1024**2)
        self.assertEqual(result["reason"],"resource_limit")
        self.assertGreater(result["peak_tree_rss_bytes"],64*1024**2)
        self.assertLess(result["wall_seconds"],5)
