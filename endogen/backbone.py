"""Frozen, cache-free Qwen adapter. No memory state lives in this module.

Decoder arithmetic and reset tracing adapted from IWT 76a3f7a,
research/associative-v2/runtime20.py (MIT, James Jackson).
"""
from collections import defaultdict
from hashlib import sha256
from operator import index
from pathlib import Path
from time import monotonic

import torch
import torch.nn.functional as F
from torch.overrides import TorchFunctionMode


MODEL_SHA256 = "671e47e0ec53c665d048b98c3ecbfd5236b5ca9c3e02ed19fc8f81f7b85140c7"
LIBRARY_SHA256 = "645538131f61107314a1fb38ee43b392ce76a16d1a6811f065b693c9552d8e18"
RESET_ATOL = 1e-3


def _check_deadline(deadline):
    if deadline is not None and monotonic() >= deadline:
        raise TimeoutError("Frozen decoder time budget exhausted")


def _require_file(path, expected, deadline):
    """Resolve and verify explicitly supplied local files before loading code or weights."""
    path = Path(path).expanduser().resolve(strict=True)
    if not path.is_file():
        raise ValueError("Expected a regular local asset file")
    digest = sha256()
    with path.open("rb") as f:
        while chunk := f.read(8 << 20):
            _check_deadline(deadline)
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f"Local asset mismatch. Required SHA-256 {expected}")
    return path


class ResetTrace(TorchFunctionMode):
    """Observe the actual pinned attention, convolution, and fresh delta-state operations."""
    def __init__(self, length):
        self.length = length
        self.convolution = []
        self.attention = []
        self.recurrent = []
        self.frames_valid = True

    def __torch_function__(self, func, types, args=(), kwargs=None):
        kw = kwargs or {}
        value = func(*args, **kw)
        if func is F.conv1d:
            self.frames_valid &= args[0].shape[-1] == self.length
            self.frames_valid &= kw.get("padding", 0) == args[1].shape[-1] - 1
            self.convolution.append(value.detach().clone())
        elif func is F.scaled_dot_product_attention:
            self.frames_valid &= all(t.shape[-2] == self.length for t in args[:3])
            self.frames_valid &= kw.get("is_causal", False)
            self.attention.append(value.detach().clone())
        elif func.__name__ == "new_zeros" and value.ndim == 4:
            self.recurrent.append((list(value.shape), float(value.abs().max())))
        return value


class FrozenDecoder:
    """CPU adapter with an independent native forward for reset verification."""

    def __init__(self, base, head_weight, *, deadline=None):
        if base.training or any(p.requires_grad for p in base.parameters()):
            raise ValueError("Expected a frozen decoder in evaluation mode")
        self.width = self.hidden_size = int(base.config.hidden_size)
        self.vocab_size = int(base.config.vocab_size)
        if (head_weight.shape != (self.vocab_size, self.width)
                or head_weight.device.type != "cpu" or head_weight.dtype != torch.float32
                or head_weight.requires_grad):
            raise ValueError("Expected a frozen fp32 CPU vocabulary matrix")
        self.base = base
        self.head_weight = head_weight
        self.deadline = deadline

    def check_deadline(self):
        _check_deadline(self.deadline)

    def _tokens(self, row):
        ids = tuple(map(index, row))
        if (not ids or len(ids) > self.base.config.max_position_embeddings
                or min(ids) < 0 or max(ids) >= self.vocab_size):
            raise ValueError("Invalid context length or token ID")
        return ids

    def _batches(self, chunks):
        # Equal lengths avoid padding and preserve the actual last position.
        groups = defaultdict(list)
        for i, row in enumerate(chunks):
            tokens = self._tokens(row)
            groups[len(tokens)].append((i, tokens))
        for group in groups.values():
            for start in range(0, len(group), 32):
                positions, ids = zip(*group[start:start + 32])
                yield list(positions), torch.tensor(ids, dtype=torch.long)

    @torch.no_grad()
    def _encode(self, ids, *, anchor=False):
        self.check_deadline()
        hidden = self.base.embed(ids)
        positions = torch.arange(ids.size(1), dtype=self.base.inv_freq.dtype)
        phase = torch.outer(positions, self.base.inv_freq)[:, None, :]
        angles = phase.cos(), phase.sin()
        # Position, causal attention and DeltaNet state start afresh on every call.
        for layer in self.base.model.layers:
            self.check_deadline()
            output = layer(hidden, angles)
            if anchor:
                rms = hidden.square().mean(-1, keepdim=True).sqrt()
                contextual = output.square().mean(-1, keepdim=True).sqrt().clamp_min(1e-8)
                return hidden + 0.125 * (rms / contextual) * output
            hidden = output
        return hidden

    def lexical(self, chunks):
        """Historical first-layer lexical pairs. Active-set addressing uses base.embed."""
        chunks = list(chunks)
        result = [None] * len(chunks)
        for positions, ids in self._batches(chunks):
            if ids.shape[1] < 2:
                raise ValueError("Expected at least two tokens for a lexical pair")
            anchors = self._encode(ids, anchor=True)
            for lane, i in enumerate(positions):
                result[i] = (anchors[lane, 1].clone(), anchors[lane, -1].clone())
        return result

    @torch.no_grad()
    def residuals(self, chunks):
        """Return one pre-final-RMS residual per independent current prefix."""
        chunks = list(chunks)
        result = torch.empty(len(chunks), self.width, dtype=torch.float32)
        for positions, ids in self._batches(chunks):
            result[positions] = self._encode(ids)[:, -1]
        return result

    @torch.no_grad()
    def head(self, residual):
        """Unrestricted output logits after the actual final RMS multiplier."""
        self.check_deadline()
        if residual.shape[-1] != self.width or residual.dtype != torch.float32:
            raise ValueError("Expected fp32 residuals with the decoder width")
        inv = torch.rsqrt(residual.square().mean(-1, keepdim=True) + self.base.config.eps)
        return F.linear(residual * inv * self.base.output_norm, self.head_weight)

    def native(self, chunks):
        return self.head(self.residuals(chunks))

    @torch.no_grad()
    def verify_reset(self, history_a, history_b, query):
        """Trace query frames and compare every logit against a fresh base.forward."""
        a, b, q = map(self._tokens, (history_a, history_b, query))
        if len({a, b, q}) != 3:
            raise ValueError("Use two distinct histories and a separate query")
        self.check_deadline()
        reference = ResetTrace(len(q))
        with reference:
            ids = torch.tensor([q], dtype=torch.long)
            raw = self.base(input_ids=ids, use_cache=False).logits[:, -1].clone()
        traces = []
        for prior in (a, b):
            self.native([prior])
            trace = ResetTrace(len(q))
            with trace:
                logits = self.native([q])
            traces.append((trace, logits))
        delta = sum(int(layer.is_delta) for layer in self.base.model.layers)
        attn = len(self.base.model.layers) - delta
        if not (delta and attn):
            raise ValueError("The probe requires both hybrid layer types")

        def structure(t):
            return (bool(t.frames_valid) and len(t.convolution) == len(t.recurrent) == delta
                    and len(t.attention) == attn and all(v == 0 for _, v in t.recurrent))

        valid = structure(reference)
        rows = []
        for trace, logits in traces:
            item = {
                "trace_valid": structure(trace) and trace.recurrent == reference.recurrent,
                "max_logit_error": float((raw - logits).abs().max()),
                "same_unrestricted_winner": int(raw.argmax()) == int(logits.argmax()),
            }
            for kind in ("attention", "convolution"):
                xs, ys = getattr(reference, kind), getattr(trace, kind)
                item[kind + "_max_error"] = (
                    max(float((x - y).abs().max()) for x, y in zip(xs, ys, strict=True))
                    if len(xs) == len(ys) and xs else None)
            valid &= (item["trace_valid"] and item["same_unrestricted_winner"]
                      and all(item[k] is not None and item[k] <= RESET_ATOL for k in
                              ("max_logit_error", "attention_max_error", "convolution_max_error")))
            rows.append(item)
        between = float((traces[0][1] - traces[1][1]).abs().max())
        return {
            "status": "PASS" if valid and between <= RESET_ATOL else "FAIL",
            "tolerance": RESET_ATOL,
            "attention_layers": attn,
            "delta_and_convolution_layers": delta,
            "full_vocabulary_size": self.vocab_size,
            "reference_frames_valid": structure(reference),
            "between_histories_max_logit_difference": between,
            "history_comparisons": rows,
            "reference_winner": int(raw.argmax()),
            "query_positions": len(q),
            "history_positions": [len(a), len(b)],
        }


class FrozenQwen(FrozenDecoder):
    """The pinned local Q4 model. No graft, optimizer, download or text cache."""

    model_sha256 = MODEL_SHA256
    library_sha256 = LIBRARY_SHA256

    def __init__(self, model: Path, ggml_lib: Path, threads=8, *, deadline=None):
        from .qwen_gguf import load_gguf

        if type(threads) is not int or not 1 <= threads <= 8:
            raise ValueError("Set threads to an integer from 1 through 8")
        model = _require_file(model, MODEL_SHA256, deadline)
        library = _require_file(ggml_lib, LIBRARY_SHA256, deadline)
        torch.set_num_threads(threads)
        with torch.no_grad():
            base = load_gguf(model, ggml_lib=library).eval().requires_grad_(False)
            try:
                if (len(base.model.layers) != 40 or base.config.hidden_size != 2048
                        or base.config.vocab_size != 248320 or "output.bias" in base.store.shapes):
                    raise ValueError("Unexpected Qwen model geometry")
                weights = torch.empty(base.config.vocab_size, base.config.hidden_size,
                                      dtype=torch.float32)
                for lo in range(0, len(weights), 4096):
                    _check_deadline(deadline)
                    hi = min(lo + 4096, len(weights))
                    weights[lo:hi].copy_(base.store.tensor(base.head, slice(lo, hi),
                                                          dtype=torch.float32))
                super().__init__(base, weights, deadline=deadline)
            except BaseException:
                base.store.close()
                raise

    def close(self):
        self.base.store.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
