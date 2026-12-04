"""Fail closed on empty, mismatched, interrupted or time-skewed evidence."""
import unittest
import numpy as np

from tools.replay06 import parity, resources, CHAT


class Replay(unittest.TestCase):
    def test_chat_zero_steps_or_wrong_control(self):
        reply = dict(status="completion", active=False, tokens=[1, 2], diagnostics=dict(
            parse="chat", address="skipped", admission="skipped", retrieval="skipped",
            expression="untouched", stopping="completion_limit_or_end", fallback="ordinary"))
        vector = {"a":np.array([0.,1.,0.]), "b":np.array([0.,0.,1.])}.__getitem__
        steps = [dict(base=k, live=k, applied=0, max_error=0.) for k in ("a","b")]
        c = dict(prefix=CHAT[0], tokens=[1,2], pairs=steps)
        self.assertEqual(len(parity(c, reply, CHAT[0], True, vector)), 2)
        for k,v in (("prefix", CHAT[1]), ("tokens", []), ("pairs", steps[:1]),
                    ("pairs", [dict(steps[0], applied=.1), steps[1]])):
            with self.assertRaises(ValueError):
                parity(dict(c, **{k:v}), reply, CHAT[0], True, vector)
        with self.assertRaises(ValueError):
            parity(dict(c, tokens=[], pairs=[]), dict(reply, tokens=[]), CHAT[0], True, vector)

    def test_resources(self):
        pts = [dict(ac_online=True, available_bytes=10, wall_seconds=t, sampled_cpu_seconds=t,
                    peak_tree_rss_bytes=t) for t in (0, 2)]
        r = dict(closed=True, reason="exit", exit_code=0, wall_seconds=2, limit_seconds=600,
                 cooperative_seconds=590, available_start_bytes=32*1024**3, preflight_bytes=32*1024**3,
                 peak_tree_rss_bytes=2, limit_bytes=48*1024**3, ac_start=True, ac_online=True,
                 anomalies=[], max_poll_gap_seconds=.3, max_clock_skew_seconds=.001,
                 checkpoints=pts, started_utc="start", sampled_cpu_seconds=2)
        partial = dict(r, closed=False, checkpoints=pts[:-1])
        rows = [dict(cpu=1,elapsed=1)]
        resources(r, partial, rows)
        for k, v in (("closed",False),("exit_code",1),("max_poll_gap_seconds",6),
                     ("max_clock_skew_seconds",3),("wall_seconds",601),("ac_online",False)):
            with self.assertRaises(ValueError):
                resources(dict(r, **{k:v}), partial, rows)
        with self.assertRaises(ValueError):
            resources(r, dict(partial, checkpoints=[]), rows)
