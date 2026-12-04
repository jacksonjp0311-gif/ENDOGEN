"""Compare local ENDOGEN with a clean pinned IWT clone using synthetic tensors only.

Run python -B tools/source_parity.py PATH_TO_TRUSTED_IWT_CLONE. This imports
the public research code in that checkout. No checkpoint or network is used.
"""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from endogen.reader import RawReader, stop_signal
from endogen.relevance import MARKERS
from endogen.state import Memory

PIN = "76a3f7ada1cb43a47e0bb6ac83530835dbece526"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def reference(root):
    def git(*args):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(root), *args], text=True
        ).strip()

    check(git("rev-parse", "HEAD") == PIN, "Wrong IWT revision")
    check(not git("status", "--porcelain", "--untracked-files=all"), "Use a clean IWT clone")
    research = root / "research"
    train = research / "qualification-v3-0/panels/train.json"
    check(json.loads(train.read_bytes())["markers"] == MARKERS, "Different role grammar")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(research / "alignment-v3-3"))
    import alignment33
    import influence32
    import interface30
    import termination32

    for name in ("alignment33", "influence32", "interface30", "termination32",
                 "address25", "bank26", "geometry24"):
        check(Path(sys.modules[name].__file__).resolve().is_relative_to(research),
              f"Wrong source for {name}")
    return SimpleNamespace(Memory=interface30.Memory, Aligned=alignment33.Aligned,
                           metric=influence32.metric, stop=termination32.stop_signal)


def fixture():
    """Tiny vocabulary with the same 2,048-dimensional numerical interface."""
    rng = torch.Generator(device="cpu").manual_seed(33001)
    embeddings = torch.randn(256, 2048, generator=rng)
    weights = torch.randn(256, 2048, generator=rng) * .04
    scale = torch.rand(2048, generator=rng) + .5
    eps = 1e-6
    base = SimpleNamespace(config=SimpleNamespace(eps=eps), output_norm=scale,
                           embed=lambda ids: embeddings[ids])

    def head(h):
        x = h * (h.square().mean(1, keepdim=True) + eps).rsqrt()
        return torch.nn.functional.linear(x * scale, weights)

    return SimpleNamespace(base=base, head=head, head_weight=weights, check_deadline=lambda: None)


def compact_markers():
    # Only relabel IDs to fit the small synthetic vocabulary. Keep grammar and
    # all equalities between reserved tokens, including natural-language roles.
    mapping = {}

    def relabel(x):
        if isinstance(x, dict):
            return {k: relabel(v) for k, v in x.items()}
        if isinstance(x, list):
            return [relabel(v) for v in x]
        if type(x) is int:
            return mapping.setdefault(x, len(mapping))
        return x

    result = relabel(MARKERS)
    check(len(mapping) < 200, "Reserved vocabulary overlaps fixture")
    return result


@torch.no_grad()
def compare(root):
    ref = reference(root)
    rt = fixture()
    markers = compact_markers()
    old = ref.Aligned(ref.metric(rt), [1, 0, 0], "raw")
    new = RawReader(rt)
    check(torch.equal(old.factor, new.factor), "Head metric differs")
    k, r, v = markers["fields"][0]
    a, b = [k, 200, r, 201, v], [k, 202, r, 201, v]

    def store(query, *tokens):
        return [*query[:-1], markers["today"], v, *tokens]

    # The two rightmost entries are the expected lengths or rejection reasons.
    events = [
        ("store", store(a, 210, 211), "ok", 2, "missing"),
        ("store", store(b, 212), "ok", 2, 1),
        ("store", store(a, 211, 211, 212, 213), "ok", 4, 1),
        ("store", store(a, 210, 211, 212, 213, 214), "selector", "quarantined", 1),
        ("store", store(a, 214), "ok", 1, 1),
        ("delete", a, "ok", "missing", 1),
        ("delete", a, "missing", "missing", 1),
        ("delete", b, "ok", "missing", "missing"),
    ]
    counts = Counter()
    for seed in (201, 202):
        profile = SimpleNamespace(seed=seed, width=2048, key_dim=62,
                                  arm="B_gate", value_norm=math.sqrt(2048))
        left, right = (cls(rt, profile, markers) for cls in (ref.Memory, Memory))
        check(left.dumps() == right.dumps(), "Initial bytes differ")
        rng = torch.Generator(device="cpu").manual_seed(44000 + seed)
        for operation, ids, status, first, second in events:
            check(getattr(left, operation)(ids) == getattr(right, operation)(ids) == status,
                  "Transaction status mismatch")
            check(left.dumps() == right.dumps(), "State bytes differ")
            counts["state_transitions"] += 1
            # Cross-load from the other implementation, without retaining a cache.
            left, right = (ref.Memory.loads(rt, profile, markers, right.dumps(), left.core),
                           Memory.loads(rt, profile, markers, left.dumps(), right.core))
            rows, mask = [], []
            for query, expected in ((a, first), (b, second)):
                for p in range(4):
                    x, y = left.read(query, p), right.read(query, p)
                    check(torch.equal(x[0], y[0]) and x[1:] == y[1:], "Read mismatch")
                    active = type(expected) is int and p < expected
                    reason = "ok" if active else expected if isinstance(expected, str) else "missing"
                    check(x[3] == active and x[4] == reason, "Unexpected membership")
                    old_stop = ref.stop(left, query, p, x[3], x[1])
                    new_stop = stop_signal(right, query, p, y[3], y[1])
                    signal = 0. if not active else 1. if p + 1 == expected else -1.
                    check(old_stop == new_stop == signal, "Structural stop mismatch")
                    rows.append(y[0])
                    mask.append(active)
                    counts["read_and_stop"] += 1
                    counts["quarantined"] += int(reason == "quarantined")
            h = torch.randn(len(rows), 2048, generator=rng)
            raw, on = torch.stack(rows), torch.tensor(mask)
            before, gain = old.apply(rt, h, raw, on)
            after, amount = new.apply(rt, h, raw, on)
            check(torch.equal(before, after) and torch.equal(gain, amount), "Reader differs")
            check(torch.equal(amount > 0, on) and torch.equal(after.norm(dim=1) > 0, on),
                  "Unexpected activation")
            counts["gain_and_delta"] += len(rows)
            counts["active"] += int(on.sum())
    return dict(source=PIN, fixture="synthetic-cpu", seeds=[201, 202],
                state_bytes=len(right.dumps()), exact=dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iwt", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(2)
    print(json.dumps(compare(args.iwt.resolve()), sort_keys=True))
