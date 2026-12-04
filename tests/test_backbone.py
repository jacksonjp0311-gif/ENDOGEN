"""Synthetic-only fixtures adapted from IWT 76a3f7a test_runtime20.py (MIT)."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import torch
from torch import nn
import torch.nn.functional as F

from endogen.backbone import FrozenDecoder, FrozenQwen


class Layer(nn.Module):
    def __init__(self, delta):
        super().__init__()
        self.is_delta = delta

    def forward(self, hidden, angles):
        if self.is_delta:
            v = hidden.transpose(1, 2)
            w = torch.ones(v.size(1), 1, 2, dtype=hidden.dtype) * 0.125
            conv = F.conv1d(v, w, padding=1, groups=v.size(1))[..., :v.size(2)]
            initial = v.new_zeros(v.size(0), 1, 1, 1)
            return hidden + conv.transpose(1, 2) + initial.reshape(v.size(0), 1, 1)
        q = hidden[:, None]
        attn = F.scaled_dot_product_attention(q, q, q, is_causal=True)
        return hidden + 0.125 * attn[:, 0]


class Base(nn.Module):
    def __init__(self):
        super().__init__()
        torch.manual_seed(20203)
        self.config = SimpleNamespace(hidden_size=8, vocab_size=23, max_position_embeddings=120, eps=1e-6)
        self.embed = nn.Embedding(23, 8)
        self.model = nn.Module()
        self.model.layers = nn.ModuleList([Layer(True), Layer(False)])
        self.register_buffer("output_norm", torch.linspace(.2, 1, 8))
        self.register_buffer("inv_freq", torch.tensor([1, .1], dtype=torch.float32))
        self.register_buffer("weights", torch.randn(23, 8) / 2)
        self.eval().requires_grad_(False)

    def forward(self, input_ids, use_cache=False):
        if use_cache:
            raise ValueError("No cache on this fixture")
        hidden = self.embed(input_ids)
        phase = torch.outer(torch.arange(input_ids.size(1)).float(), self.inv_freq)[:, None, :]
        for layer in self.model.layers:
            hidden = layer(hidden, (phase.cos(), phase.sin()))
        z = hidden * torch.rsqrt(hidden.square().mean(-1, keepdim=True) + self.config.eps) * self.output_norm
        return SimpleNamespace(logits=F.linear(z, self.weights))


class AdapterTests(unittest.TestCase):
    def setUp(self):
        with torch.random.fork_rng():
            self.base = Base()
        self.rt = FrozenDecoder(self.base, self.base.weights)

    def test_grouping_reorders_to_input_and_matches_native(self):
        chunks = [[3, 5], [7], [2, 6], [8, 0, 3]]
        expected = torch.cat([self.base(torch.tensor([q])).logits[:, -1] for q in chunks])
        got = self.rt.residuals(chunks)
        self.assertEqual(tuple(got.shape), (4, 8))
        torch.testing.assert_close(self.rt.head(got), expected)
        self.assertFalse(self.rt.head(got.requires_grad_()).requires_grad)
        self.assertFalse(any(p.requires_grad for p in self.rt.base.parameters()))

    def test_invalid_inputs_do_not_reach_decoder(self):
        for bad in ([], [-1], [23], [1] * 121):
            with self.assertRaises(ValueError):
                self.rt.residuals([bad])
        with self.assertRaises(ValueError):
            self.rt.head(torch.zeros(2, 7))
        with self.assertRaises(ValueError):
            self.rt.verify_reset([2], [2], [1])
        self.rt.deadline = monotonic() - 1
        with self.assertRaises(TimeoutError):
            self.rt.native([[1]])

    def test_reject_trainable_parameters_and_head(self):
        with self.assertRaises(ValueError):
            FrozenDecoder(self.base, self.base.weights.clone().requires_grad_())
        with self.assertRaises(ValueError):
            FrozenDecoder(self.base.requires_grad_(True), self.base.weights)

    def test_unverified_assets_never_load(self):
        with TemporaryDirectory() as tmp, patch("endogen.qwen_gguf.load_gguf") as loader:
            f = Path(tmp) / "test.gguf"
            f.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                FrozenQwen(f, f)
            with patch("endogen.backbone.MODEL_SHA256", sha256(f.read_bytes()).hexdigest()):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    FrozenQwen(f, f)
            with self.assertRaises(ValueError):
                FrozenQwen(f, f, threads=9)
            loader.assert_not_called()

    def test_lexical_pairs_are_causal(self):
        first, second, third = self.rt.lexical([[2, 4, 1], [2, 4, 3], [2, 9, 1]])
        torch.testing.assert_close(first[0], second[0])
        self.assertFalse(torch.equal(first[1], third[1]))
        with self.assertRaises(ValueError):
            self.rt.lexical([[1]])

    def test_context_reset_traces_both_hybrid_paths(self):
        report = self.rt.verify_reset([1, 2], [8, 10, 9], [3, 4])
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["attention_layers"], 1)
        self.assertEqual(report["delta_and_convolution_layers"], 1)
        self.assertEqual(report["full_vocabulary_size"], 23)
        self.assertEqual(report["between_histories_max_logit_difference"], 0.)
        self.assertTrue(all(r["trace_valid"] for r in report["history_comparisons"]))

    def test_context_reset_rejects_contaminated_residual(self):
        calls = []

        def leak(_layer, _inputs, x):
            calls.append(True)
            return x + len(calls) * torch.linspace(-0.01, 0.05, 8)

        hook = self.base.model.layers[0].register_forward_hook(leak)
        try:
            report = self.rt.verify_reset([1, 2], [8, 10, 9], [3, 4])
        finally:
            hook.remove()
        self.assertEqual(report["status"], "FAIL")
        self.assertGreater(report["between_histories_max_logit_difference"], report["tolerance"])


if __name__ == "__main__":
    unittest.main()
