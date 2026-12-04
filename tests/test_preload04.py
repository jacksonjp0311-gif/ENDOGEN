"""Run the worker setup up to the comparator digest, without loading model assets."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools import smoke04


class Preload(unittest.TestCase):
    def test_reject_wrong_comparator_before_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            gate = Path(tmp)/"fixture"
            gate.write_bytes(b"not the registered comparator")
            with patch("torch.set_num_interop_threads"), patch("torch.use_deterministic_algorithms"), \
                    patch("torch.load") as load, patch("endogen.backbone.FrozenQwen") as model:
                with self.assertRaisesRegex(ValueError, "seed 201"):
                    smoke04.execute(SimpleNamespace(gate=gate))
                load.assert_not_called()
                model.assert_not_called()
            self.assertEqual(smoke04.LIMIT, 593)
