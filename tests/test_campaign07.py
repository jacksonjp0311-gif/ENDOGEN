"""Offline schedule, independent-control and resume checks."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

import torch

from tools.panel07 import schedule
from tools.smoke07 import fresh, ordinary


class MatchedControl(unittest.TestCase):
    def test_fresh_and_replay_refusal(self):
        rows = list(schedule())
        self.assertEqual(len(set((g,c) for g,c,_ in rows)), 32)
        with TemporaryDirectory() as folder:
            root = Path(folder)
            fresh(root)
            stored = root/"evidence"/"demo"
            stored.mkdir(parents=True)
            (stored/"trace.jsonl").write_text(json.dumps(dict(line=rows[8][2]))+"\n")
            with self.assertRaisesRegex(ValueError, "Case already scored"):
                fresh(root)

    def test_independent_native_prefix_stop_and_display(self):
        seen = []
        def native(rows):
            seen.append(list(rows[0]))
            return torch.tensor([[0., 1., 2.] if len(seen)==1 else [0., 2., 1.]])
        text = SimpleNamespace(end={1}, decode=lambda ids: str(ids))
        frames = [(None, torch.zeros(2), torch.tensor([3.,0.,1.]))]*2
        with TemporaryDirectory() as folder:
            result = ordinary(SimpleNamespace(native=native),text,[7],16,frames,
                              Path(folder)/"trace",[[7],[7,0]])
        self.assertEqual(seen, [[7],[7,2]])
        self.assertEqual(result["inputs"], [[7],[7,0]])
        self.assertEqual(result["tokens"], [2,1])
        self.assertEqual(result["stop"], "end")
        self.assertEqual(result["text"], "[2]")
        self.assertEqual(result["pairs"][0]["max_error"], 3.)

    def test_cap_and_no_frames(self):
        rt = SimpleNamespace(native=lambda rows: torch.tensor([[2.,1.]]))
        text = SimpleNamespace(end={1},decode=str)
        result = ordinary(rt,text,[7],16,[],None,[])
        self.assertEqual(result["pairs"], [])
        self.assertEqual(result["tokens"], [0]*16)
        self.assertEqual(result["stop"], "limit")
