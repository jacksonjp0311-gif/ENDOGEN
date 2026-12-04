"""Read-only logit-range audit. NumPy only. No serving path or label-dependent decisions."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

import numpy as np
from tools.precision04 import INTEGRAL_TOL, SCALAR_TOL

PIN = "44d63726f44f73a1995c98fd1f2c7c534819dbed13306ba9ea2b2f84a083ecfa"
ERRORS = ("identity_error", "tilt_error", "error64", "error128", "order_gap",
          "nll_violation", "kl_violation")


@lru_cache(maxsize=2)
def _rule(order):
    # Golub-Welsch on the Legendre Jacobi matrix, then map [-1,1] to [0,1].
    k = np.arange(1, order, dtype=float)
    j = np.diag(k / np.sqrt(4*k*k - 1), 1)
    nodes, vectors = np.linalg.eigh(j + j.T)
    return tuple(zip((nodes+1)/2, vectors[0]**2, strict=True))


def _path(z, d, order):
    if not d.any():
        return 0.
    terms = []
    for t, w in _rule(order):
        a = z + t*d
        mass = np.exp(a - a.max())
        mass /= mass.sum()
        # Center before squaring to avoid subtracting two large raw moments.
        centered = d - np.sum(mass*d)
        terms.append(w * (1-t) * np.sum(mass * np.square(centered)))
    return math.fsum(terms)


def _logp(z):
    a = z - z.max()
    blocks = np.logaddexp.reduceat(a, np.arange(0, len(a), 128))
    return a - np.logaddexp.reduce(blocks)


def verify(z, changed, y=None):
    """Audit one pair. Without a label the bound and identity still cover every token."""
    z, changed = (np.asarray(x, dtype=np.float64) for x in (z, changed))
    if z.ndim != 1 or z.shape != changed.shape or not z.size:
        raise ValueError("Expected two matching nonempty vectors")
    if not np.isfinite(z).all() or not np.isfinite(changed).all():
        raise ValueError("Nonfinite logits")
    if y is not None and (isinstance(y, (bool, np.bool_)) or
                          not isinstance(y, (int, np.integer)) or not 0 <= y < z.size):
        raise ValueError("Invalid target index")
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        a, b = _logp(z), _logp(changed)
        losses = a - b
        p = np.exp(a)
        p /= p.sum()
        kl = float(np.sum(p*losses))
        delta = changed - z
        span = float(np.ptp(delta))
        upper = span * (span / 8)
        # Remove the same constant from all changes before computing the target term.
        offset = delta[z.argmax()]
        d = delta - offset
        expected = np.sum(p*d)
        terms = expected - d
        residual = float(np.max(np.abs((losses - kl) - terms)))
        # Independent partition and expectation, using direct exp sums.
        x = z - z.max()
        v = x + d
        xmass = np.exp(x)
        log_ratio = v.max() + np.log(np.exp(v-v.max()).sum()) - np.log(xmass.sum())
        tilt = float(log_ratio - np.sum(xmass*d)/xmass.sum())
        i64, i128 = (_path(x, d, n) for n in (64, 128))
    out = dict(range=span, kl_bound=upper, kl_pq=kl, tilt_kl=tilt, max_excess=float(losses.max()),
               min_excess=float(losses.min()), integral64=i64, integral128=i128,
               identity_error=residual, tilt_error=abs(kl-tilt), error64=abs(kl-i64),
               error128=abs(kl-i128), order_gap=abs(i64-i128),
               nll_violation=max(0., float(losses.max())-span),
               kl_violation=max(0., kl-upper, -kl), expected_change=float(expected+offset))
    for key, values in (("before_nll", -a), ("after_nll", -b), ("target_change", delta),
                        ("term", terms), ("excess", losses)):
        out[key] = None if y is None else float(values[y])
    if any(v is not None and not math.isfinite(v) for v in out.values()):
        raise ValueError("Nonfinite diagnostic")
    out["changed_top"] = bool(z.argmax() != changed.argmax())
    out["passed"] = bool(max(residual, out["tilt_error"], out["nll_violation"],
                             out["kl_violation"]) <= SCALAR_TOL
                         and max(out["error64"], out["error128"], out["order_gap"]) <= INTEGRAL_TOL)
    return out


def archive():
    """Check the v0.6 manifest, recompute all 12 distribution pairs and compare saved scores."""
    from tools.lab03 import get_vector
    from tools.replay06 import PROSE

    folder = ROOT/"evidence/v0.6.0"
    data = (folder/"sha256.json").read_bytes()
    if sha256(data).hexdigest() != PIN:
        raise ValueError("Unexpected v0.6 manifest")
    original = json.loads(data)

    def read(name):
        blob = (folder/name).read_bytes()
        if sha256(blob).hexdigest() != original["evidence/v0.6.0/"+name]:
            raise ValueError("v0.6 receipt drift")
        return blob

    saved = json.loads(read("summary.json"))
    reference = {(s["group"], s["arm"]):s for s in saved["scores"]}
    rows = []
    for record in map(json.loads, read("trace.jsonl").splitlines()):
        if "control" not in record:
            continue
        group, case = record["case_id"].split("/")
        g = int(group)
        pairs = record["control"]["pairs"]
        if case == "chat":
            for i, pair in enumerate(pairs):
                score = verify(*(get_vector(folder, pair[k], 248320) for k in ("base","live")))
                drift = abs(score["kl_pq"] - saved["chat"][g]["kl"][i])
                rows.append(dict(group=g, arm="chat", step=i, drift=drift, **score))
        elif case == "prose":
            pair, = pairs
            base = get_vector(folder, pair["base"], 248320)
            keys = [pair["live"], *(x["logits"] for x in record["forced"])]
            arms = ("automatic", "first", "second", "revised_second")
            for arm, key in zip(arms, keys, strict=True):
                score = verify(base, get_vector(folder, key, 248320), PROSE[g][1])
                prev = reference[g,arm]
                drift = max(abs(score[k]-prev[k]) for k in
                            ("before_nll", "after_nll", "excess", "kl_pq", "term"))
                rows.append(dict(group=g, arm=arm, drift=drift, **score))
    if len(rows) != 12 or sum(r["arm"] == "chat" for r in rows) != 4:
        raise ValueError("Unexpected pair count")
    return dict(passed=all(r["passed"] and r["drift"] <= SCALAR_TOL for r in rows),
                comparisons=len(rows), contexts=2, rows=rows,
                maxima={k:max(r[k] for r in rows) for k in (*ERRORS, "drift")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = archive()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    else:
        print("v0.6 archive", report["comparisons"], "pairs | numerical checks", report["passed"])
        print("Maximum errors", report["maxima"])
        for r in report["rows"]:
            print(r["group"], r["arm"], "R", r["range"], "KL bound", r["kl_bound"],
                  "KL", r["kl_pq"], "excess", r["excess"])
    sys.exit(int(not report["passed"]))
