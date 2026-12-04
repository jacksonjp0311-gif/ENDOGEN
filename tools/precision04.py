"""Independent, read-only full-vocabulary precision checks for ENDOGEN v0.4.

All calculations use float64. The v0.3 replay below retains its 32-node failure.
No model, tokenizer, inference module, user bank or training code is loaded.
"""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from statistics import mean
import sys

if __name__ == "__main__":
    for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[variable] = "1"

import numpy as np

SCALAR_TOL = 1e-10
INTEGRAL_TOL = 1e-7
TRACE03 = "e41ee9999bf7a45fad48b8c343dc65c010641125e09830fc5deb37a3b2f4d46c"
FIELDS = ("before_nll", "after_nll", "excess", "kl_pq", "expected_change", "target_change")
ERRORS = ("identity_error", "tilt_error", "error64", "error128", "order_gap")


@lru_cache(maxsize=3)
def _nodes(order):
    nodes, weights = np.polynomial.legendre.leggauss(order)
    return tuple(zip((1 + nodes) / 2, weights * (1 - nodes) / 4, strict=True))


def _integrate(z, delta, order):
    """Integrate (1-t) Var_{softmax(z+t*delta)}(delta) with centered deviations."""
    # Remove a common shift before interpolation. The softmax and variance are invariant.
    d = delta - delta[z.argmax()]
    if not d.any():
        return 0.0
    scores = np.empty_like(z)
    centered = np.empty_like(z)
    terms = []
    for t, weight in _nodes(order):
        np.multiply(d, t, out=scores)
        scores += z
        scores -= scores.max()
        np.exp(scores, out=scores)
        norm = scores.sum()
        np.multiply(scores, d, out=centered)
        np.subtract(d, centered.sum() / norm, out=centered)
        np.square(centered, out=centered)
        centered *= scores
        terms.append(weight * centered.sum() / norm)
    return math.fsum(terms)


def _log_probs(values):
    shifted = values - values.max()
    return shifted - np.log(np.exp(shifted).sum())


def _tilted_kl(z, delta):
    """KL = log E_p exp(d) - E_p d using a separate log-add-exp partition."""
    # The independent reference uses neither log-probability vector from the direct sum.
    logits = z - z.max()
    d = delta - delta[z.argmax()]
    # Bound the sequential roundoff of a single reduction across a large vocabulary.
    blocks = np.arange(0, logits.size, 256)
    log_mass = np.logaddexp.reduce(np.logaddexp.reduceat(logits, blocks))
    log_tilt = np.logaddexp.reduce(np.logaddexp.reduceat(logits + d, blocks)) - log_mass
    mass = np.exp(logits)
    return float(log_tilt - np.sum(mass * d) / mass.sum())


def verify(z, changed, y):
    """Score one target offline. A failed tolerance sets passed=False and preserves errors."""
    z, changed = (np.asarray(v, dtype=np.float64) for v in (z, changed))
    if z.ndim != 1 or z.shape != changed.shape or not z.size:
        raise ValueError("Expected two equally sized nonempty logit vectors")
    if isinstance(y, (bool, np.bool_)) or not isinstance(y, (int, np.integer)) or not 0 <= y < z.size:
        raise ValueError("Invalid target index")
    if not np.isfinite(z).all() or not np.isfinite(changed).all():
        raise ValueError("Nonfinite logits")
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        lp, lq = _log_probs(z), _log_probs(changed)
        prob, delta = np.exp(lp), changed - z
        kl = float(np.sum(prob * (lp - lq)))
        tilt = _tilted_kl(z, delta)
        expected, target = float(np.sum(prob * delta)), float(delta[y])
        term, excess = expected - target, float(lp[y] - lq[y])
        i64, i128 = (_integrate(z, delta, n) for n in (64, 128))
    result = dict(before_nll=float(-lp[y]), after_nll=float(-lq[y]), excess=excess,
                  kl_pq=kl, expected_change=expected, target_change=target, term=term,
                  tilt_kl=tilt, integral64=i64, integral128=i128,
                  identity_error=abs(excess - kl - term), tilt_error=abs(tilt - kl),
                  error64=abs(kl - i64), error128=abs(kl - i128), order_gap=abs(i64 - i128))
    if not all(math.isfinite(x) for x in result.values()):
        raise ValueError("Nonfinite precision result")
    result["changed_top"] = bool(z.argmax() != changed.argmax())
    result["passed"] = bool(min(kl, tilt) >= -SCALAR_TOL and
                            max(result["identity_error"], result["tilt_error"]) <= SCALAR_TOL and
                            max(result["error64"], result["error128"], result["order_gap"]) <= INTEGRAL_TOL)
    return result


def _summary(rows):
    contexts = {}
    for group in sorted({r["group"] for r in rows}):
        part = [r for r in rows if r["group"] == group]
        contexts[str(group)] = {k: mean(r[k] for r in part) for k in ("excess", "kl_pq", "term")}
    return dict(n=len(rows), contexts=contexts, equal_context={
        k: mean(c[k] for c in contexts.values()) for k in ("excess", "kl_pq", "term")})


def archive():
    """Replay all 40 scalar comparisons, evaluating identical vector pairs only once."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from tools.lab03 import HERE, get_vector

    trace = (HERE / "trace.jsonl").read_bytes()
    if sha256(trace).hexdigest() != TRACE03:
        raise ValueError("Expected the unchanged v0.3 trace")
    rows, cache, failures, archive_errors = [], {}, [], []
    for record in map(json.loads, trace.splitlines()):
        if record["kind"] != "prose":
            continue
        vectors = record["vectors"]
        z = get_vector(HERE, vectors["base"], 248320)
        y = record["target"]
        first = ("initial", "other")[record["case"]]
        jobs = [("automatic", "base", vectors["automatic"], record["automatic"], False, None)]
        for arm, name in (("raw", "raw_forced"), ("repaired", "forced")):
            jobs.append(("first", arm, vectors[name], record[name], False, first))
        for a, b in zip(record["second"][::2], record["second"][1::2], strict=True):
            different = a["donor_sha256"] != b["donor_sha256"]
            for probe in (a, b):
                jobs.append(("second", probe["arm"], probe["logits"], probe["metrics"],
                             different, probe["case"]))
        for position, arm, key, old, different, source in jobs:
            ref = (vectors["base"], key, y)
            if ref not in cache:
                changed = get_vector(HERE, key, z.size)
                result = verify(z, changed, y)
                i32 = _integrate(z.astype(float), changed.astype(float) - z, 32)
                cache[ref] = dict(result, integral32=i32, error32=abs(result["kl_pq"] - i32))
            out = cache[ref]
            delta = max(abs(out[k] - old[k]) for k in FIELDS)
            if old["changed_top"] != out["changed_top"]:
                raise ValueError("Archived winner change mismatch")
            if "integral" in old:
                delta = max(delta, abs(out["integral32"] - old["integral"]),
                            abs(out["error32"] - old["integral_error"]))
            archive_errors.append(delta)
            row = dict(group=record["group"], prompt=record["case"], position=position,
                       arm=arm, source=source, different=different, **out)
            rows.append(row)
            if "integral" in old and out["error32"] > INTEGRAL_TOL:
                failures.append([row["group"], source, arm])
    if len(rows) != 40 or failures != [[1, "latest", "repaired"]]:
        raise ValueError("Historical rejection did not reproduce")
    summaries = {}
    for position, arm in (("automatic", "base"), ("first", "raw"), ("first", "repaired"),
                          ("second", "raw"), ("second", "repaired")):
        selected = [r for r in rows if r["position"] == position and r["arm"] == arm]
        summaries[position+"_"+arm] = _summary(selected)
        if position == "second":
            summaries["changed_second_"+arm] = _summary([r for r in selected if r["different"]])
    return dict(historical_decision="HOLD", historical_failures=failures,
                v04_precision_passed=all(r["passed"] for r in rows) and max(archive_errors) <= SCALAR_TOL,
                comparisons=len(rows), unique_key_count=len(cache), max_archive_error=max(archive_errors),
                maxima={k: max(r[k] for r in rows) for k in ERRORS + ("error32",)},
                summaries=summaries, rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", required=True, help="Use only v0.3 saved outputs")
    parser.add_argument("--json", action="store_true", help="Print the complete numerical receipt")
    args = parser.parse_args()
    result = archive()
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    else:
        print("Historical v0.3 HOLD | 32-node discrepancy", result["maxima"]["error32"])
        print("Comparisons", result["comparisons"], "| v0.4 precision checks", result["v04_precision_passed"])
        print("Maximum absolute errors", result["maxima"], "| archived scalars", result["max_archive_error"])
        for name, stats in result["summaries"].items():
            print(name, stats["n"], "rows | equal-context means", stats["equal_context"])
    if not result["v04_precision_passed"]:
        raise SystemExit(1)
