"""Offline worker checks. Never load Qwen."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import json
import unittest
import torch

from tools.smoke06 import append, fresh, main, ordinary
from tools.panel06 import schedule


class Campaign(unittest.TestCase):
    def test_case_keys_and_history(self):
        if (Path(__file__).resolve().parents[1]/"evidence/v0.6.0/trace.jsonl").exists():
            # Publication intentionally locks out a second scoring of these inputs.
            with self.assertRaisesRegex(ValueError, "Case already scored"):
                fresh()
        else:
            fresh()
        rows = list(schedule())
        self.assertEqual(len(set((g, c) for g, c, _ in rows)), 26)
        self.assertEqual([r[1] for r in rows[:2]], ["teach", "teach"])

    def test_existing_directory_cannot_launch(self):
        with TemporaryDirectory() as out:
            argv = ["smoke", "--model", "unused", "--python", "unused", "--ggml-lib", "unused", "--out", out]
            # Give this test a separate empty evidence root. The real archive
            # independently rejects duplicate cases before directory creation.
            with (patch("sys.argv", argv), patch("tools.smoke06.ROOT", Path(out)),
                  patch("tools.smoke06.supervise") as monitor):
                with self.assertRaises(FileExistsError):
                    main()
                monitor.assert_not_called()

    def test_control_advances_independent_prefix(self):
        with TemporaryDirectory() as folder:
            trace = Path(folder)/"trace.jsonl"
            append(trace, kind="first")
            append(trace, kind="second")
            self.assertEqual([json.loads(x)["kind"] for x in trace.read_bytes().splitlines()], ["first","second"])
            seen = []
            def native(rows):
                seen.append(rows[0])
                return torch.tensor([[0., 2., 1.]])
            text = SimpleNamespace(encode=lambda s:[123], end=set())
            frames = [(None, torch.zeros(1), torch.tensor([3., 0., 1.]))]*2
            result = ordinary(SimpleNamespace(native=native), text, 0, "chat", frames, trace)
            self.assertEqual(seen[1], (*seen[0], 1))
            self.assertEqual(result["tokens"], [1, 1])
            self.assertEqual(result["pairs"][1]["max_error"], 3.)
