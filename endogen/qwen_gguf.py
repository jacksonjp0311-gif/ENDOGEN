"""Differentiable text-only reader for the qwen35moe GGUF architecture.

Weight storage is owned by the local GGUF reader. A frozen matmul needs its
matrix again in backward, so reload it there instead of retaining every
dequantized expert until the end of the graph. Intended for short probes.
"""

from types import SimpleNamespace

import torch
from torch import nn
from torch.nn import functional as F

from .gguf_weights import GGUFWeights


class _FrozenLinear(torch.autograd.Function):
    @staticmethod
    def forward(ctx, hidden, store, name, index):
        ctx.store, ctx.name, ctx.index = store, name, index
        weight = store.tensor(name, index, device=hidden.device, dtype=hidden.dtype)
        return F.linear(hidden, weight)

    @staticmethod
    def backward(ctx, grad):
        weight = ctx.store.tensor(ctx.name, ctx.index, device=grad.device, dtype=grad.dtype)
        return grad @ weight, None, None, None


def rms(x, scale, eps):
    # GGUF stores the effective RMS multiplier (the HF zero-center offset is folded in).
    return x * torch.rsqrt(x.square().mean(-1, keepdim=True) + eps) * scale


class Embedding(nn.Module):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.num_embeddings, self.embedding_dim = store.shapes["token_embd.weight"]
        self.register_buffer("placement", torch.empty(0), persistent=False)

    def forward(self, ids):
        if ids.dtype not in (torch.int32, torch.int64) or ids.numel() == 0:
            raise ValueError("Provide a nonempty tensor of integer token IDs.")
        if ids.min().item() < 0 or ids.max().item() >= self.num_embeddings:
            raise ValueError("Token ID outside the local checkpoint vocabulary.")
        rows = self.store.tensor("token_embd.weight", ids.reshape(-1).tolist(),
                                 device=self.placement.device, dtype=self.placement.dtype)
        return rows.reshape(*ids.shape, self.embedding_dim)


class DecoderLayer(nn.Module):
    def __init__(self, store, index, config):
        super().__init__()
        self.store = store
        self.prefix = f"blk.{index}."
        self.config = config
        self.is_delta = self.prefix + "ssm_a" in store.shapes
        if self.is_delta != ((index + 1) % config.attention_interval != 0):
            raise ValueError(f"Hybrid layer type disagrees with the checkpoint interval at layer {index}.")
        vectors = ["attn_norm.weight", "post_attention_norm.weight", "ffn_gate_inp_shexp.weight"]
        matrices = ["ffn_gate_inp", "ffn_gate_shexp", "ffn_up_shexp", "ffn_down_shexp",
                    "ffn_gate_exps", "ffn_up_exps", "ffn_down_exps"]
        if self.is_delta:
            vectors += ["ssm_a", "ssm_dt.bias", "ssm_conv1d.weight", "ssm_norm.weight"]
            matrices += ["attn_qkv", "attn_gate", "ssm_alpha", "ssm_beta", "ssm_out"]
        else:
            vectors += ["attn_k_norm.weight", "attn_q_norm.weight"]
            matrices += ["attn_q", "attn_k", "attn_v", "attn_output"]
        expected = set(vectors) | {name + ".weight" for name in matrices}
        actual = {key.removeprefix(self.prefix) for key in store.shapes if key.startswith(self.prefix)}
        if expected != actual:
            raise ValueError(f"Unsupported layer {index} tensor layout: {sorted(expected ^ actual)}")
        for key in vectors:
            self.register_buffer(key.replace(".", "_"), store.tensor(self.prefix + key), persistent=False)

    def linear(self, x, name, expert=None):
        return _FrozenLinear.apply(x, self.store, self.prefix + name + ".weight", expert)

    def moe(self, hidden):
        x = hidden.reshape(-1, hidden.shape[-1])
        shared = F.silu(self.linear(x, "ffn_gate_shexp")) * self.linear(x, "ffn_up_shexp")
        shared = self.linear(shared, "ffn_down_shexp") * (x @ self.ffn_gate_inp_shexp_weight).sigmoid()[:, None]
        # Preserve checkpoint routing: softmax, original top-k, then renormalize.
        probabilities = self.linear(x, "ffn_gate_inp").float().softmax(-1)
        weights, indices = probabilities.topk(self.config.experts_per_token, dim=-1)
        weights = weights / weights.sum(-1, keepdim=True)
        summed = torch.zeros_like(x)
        for expert in indices.unique().tolist():
            token, rank = torch.where(indices == expert)
            active = x.index_select(0, token)
            product = F.silu(self.linear(active, "ffn_gate_exps", expert)) * self.linear(active, "ffn_up_exps", expert)
            routed = self.linear(product, "ffn_down_exps", expert)
            summed.index_add_(0, token, routed * weights[token, rank, None].to(routed.dtype))
        return (summed + shared).reshape_as(hidden)

    def attention(self, x, angles):
        c = self.config
        b, t = x.shape[:2]
        q, gate = self.linear(x, "attn_q").view(b, t, c.heads, 2 * c.head_dim).chunk(2, dim=-1)
        k = self.linear(x, "attn_k").view(b, t, c.kv_heads, c.head_dim)
        v = self.linear(x, "attn_v").view(b, t, c.kv_heads, c.head_dim)

        def rotate(states, scale):
            states = rms(states, scale, c.eps)
            left, right = states[..., :c.rotary_dim].chunk(2, dim=-1)
            cos, sin = angles
            rotated = (left * cos - right * sin, right * cos + left * sin)
            return torch.cat((*rotated, states[..., c.rotary_dim:]), dim=-1).transpose(1, 2)

        q = rotate(q, self.attn_q_norm_weight)
        k = rotate(k, self.attn_k_norm_weight)
        repeats = c.heads // c.kv_heads
        k = k.repeat_interleave(repeats, dim=1)
        v = v.transpose(1, 2).repeat_interleave(repeats, dim=1)
        output = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        return self.linear((output.transpose(1, 2) * gate.sigmoid()).reshape(b, t, -1), "attn_output")

    def delta_net(self, x):
        c = self.config
        b, t = x.shape[:2]
        mix = self.linear(x, "attn_qkv").transpose(1, 2)
        conv = self.ssm_conv1d_weight.unsqueeze(1)
        mix = F.conv1d(mix, conv, padding=conv.size(-1) - 1, groups=conv.size(0))[..., :t]
        mix = F.silu(mix.transpose(1, 2))
        key_size = c.key_heads * c.state_size
        q, k, v = mix.split([key_size, key_size, c.inner_size], dim=-1)
        value_dim = c.inner_size // c.value_heads
        v = v.reshape(b, t, c.value_heads, value_dim)
        gate = self.linear(x, "attn_gate").reshape_as(v)
        beta = self.linear(x, "ssm_beta").sigmoid()
        # GGUF ssm_a already stores -exp(A_log).
        decay = (self.ssm_a * F.softplus(self.linear(x, "ssm_alpha") + self.ssm_dt_bias)).exp()

        def key_heads(tensor):
            heads = tensor.reshape(b, t, c.key_heads, c.state_size)
            heads = heads * torch.rsqrt(heads.square().sum(-1, keepdim=True) + c.eps)
            # GGUF groups value heads by repetition, matching ggml_repeat.
            return heads.repeat(1, 1, c.value_heads // c.key_heads, 1)

        q = key_heads(q) * c.state_size ** -0.5
        k = key_heads(k)
        state = x.new_zeros(b, c.value_heads, c.state_size, value_dim)
        output = []
        for i in range(t):
            state = state * decay[:, i, :, None, None]
            key = k[:, i].unsqueeze(-2)
            difference = (v[:, i] - (key @ state).squeeze(-2)) * beta[:, i, :, None]
            state = state + key.transpose(-2, -1) * difference.unsqueeze(-2)
            output.append((q[:, i].unsqueeze(-2) @ state).squeeze(-2))
        output = rms(torch.stack(output, dim=1), self.ssm_norm_weight, c.eps) * F.silu(gate)
        return self.linear(output.flatten(-2), "ssm_out")

    def forward(self, hidden, angles):
        x = rms(hidden, self.attn_norm_weight, self.config.eps)
        hidden = hidden + (self.delta_net(x) if self.is_delta else self.attention(x, angles))
        return hidden + self.moe(rms(hidden, self.post_attention_norm_weight, self.config.eps))


class GGUFDecoder(nn.Module):
    def __init__(self, store):
        super().__init__()
        if store.meta.get("general.architecture") != "qwen35moe":
            raise ValueError("The GGUF text loader supports the qwen35moe architecture.")
        fields = {k.removeprefix("qwen35moe."): v for k, v in store.meta.items() if k.startswith("qwen35moe.")}
        # The layout below is for the selected 35B-A3B model, including the
        # original expert gate. Reject other layouts and unhandled overrides
        # (expert scaling/grouping, alternate RoPE, extra MTP blocks, etc.).
        geometry = {"block_count": 40, "embedding_length": 2048,
                    "attention.head_count": 16, "attention.head_count_kv": 2,
                    "attention.key_length": 256, "attention.value_length": 256,
                    "expert_count": 256, "expert_used_count": 8,
                    "expert_feed_forward_length": 512, "expert_shared_feed_forward_length": 512,
                    "ssm.group_count": 16, "ssm.time_step_rank": 32, "ssm.state_size": 128,
                    "ssm.conv_kernel": 4, "ssm.inner_size": 4096, "full_attention_interval": 4,
                    "rope.dimension_count": 64}
        for key, expected in geometry.items():
            if fields.get(key) != expected:
                raise ValueError(f"Expected Qwen3.6-35B-A3B {key}={expected}, got {fields.get(key)!r}.")
        supported = {"rope.freq_base", "rope.dimension_sections", "rope.scaling.type",
                     "context_length", "attention.layer_norm_rms_epsilon", "vocab_size"}
        unknown = fields.keys() - geometry.keys() - supported
        if unknown:
            raise ValueError(f"Unsupported qwen35moe metadata: {', '.join(sorted(unknown))}")
        if fields.get("rope.scaling.type", "none") != "none":
            raise ValueError("Scaled RoPE is unsupported in this GGUF adapter.")
        self.config = SimpleNamespace(
            heads=fields["attention.head_count"], kv_heads=fields["attention.head_count_kv"],
            head_dim=fields["attention.key_length"], experts_per_token=fields["expert_used_count"],
            eps=fields["attention.layer_norm_rms_epsilon"], rotary_dim=fields["rope.dimension_count"],
            key_heads=fields["ssm.group_count"], value_heads=fields["ssm.time_step_rank"],
            state_size=fields["ssm.state_size"], inner_size=fields["ssm.inner_size"],
            hidden_size=fields["embedding_length"], vocab_size=store.shapes["token_embd.weight"][0],
            attention_interval=fields["full_attention_interval"],
            max_position_embeddings=fields["context_length"], model_type="qwen3_5_moe_text",
        )
        c = self.config
        self.store = store
        self.embed = Embedding(store)
        self.model = nn.Module()
        self.model.layers = nn.ModuleList(DecoderLayer(store, i, c) for i in range(fields["block_count"]))
        global_names = {key for key in store.shapes if not key.startswith("blk.")}
        extra = global_names - {"token_embd.weight", "output_norm.weight", "output.weight"}
        if extra:
            raise ValueError(f"Unsupported GGUF global tensors: {sorted(extra)}")
        self.register_buffer("output_norm", store.tensor("output_norm.weight"), persistent=False)
        inv_freq = fields["rope.freq_base"] ** (-torch.arange(0, c.rotary_dim, 2).float() / c.rotary_dim)
        self.register_buffer("inv_freq", inv_freq, persistent=False)
        self.head = "output.weight" if "output.weight" in store.shapes else "token_embd.weight"

    def get_input_embeddings(self):
        return self.embed

    def forward(self, input_ids, use_cache=False):
        if use_cache:
            raise ValueError("The GGUF training adapter consumes full chunks without a KV cache.")
        if input_ids.ndim != 2 or not 1 <= input_ids.size(1) <= self.config.max_position_embeddings:
            raise ValueError("Expected unpadded token IDs with a valid text context length.")
        hidden = self.embed(input_ids)
        positions = torch.arange(input_ids.size(1), device=hidden.device)
        phase = torch.outer(positions.to(self.inv_freq.dtype), self.inv_freq)[:, None, :]
        angles = phase.cos(), phase.sin()
        for layer in self.model.layers:
            hidden = layer(hidden, angles)
        hidden = rms(hidden, self.output_norm, self.config.eps)
        # The full Q6 output matrix alone would expand to ~2 GB in FP32.
        vocab = self.config.vocab_size
        logits = [_FrozenLinear.apply(hidden, self.store, self.head, slice(i, min(i + 4096, vocab)))
                  for i in range(0, vocab, 4096)]
        return SimpleNamespace(logits=torch.cat(logits, dim=-1))


def load_gguf(path, *, ggml_lib=None):
    """Open a local text-only GGUF and the native GGML type decoder."""
    return GGUFDecoder(GGUFWeights(path, library=ggml_lib)).eval()
