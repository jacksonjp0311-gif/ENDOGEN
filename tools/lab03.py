"""Read-only preservation lab. Uses the supplied synthetic receipts, never model files."""
import argparse
import gzip
import hashlib
import itertools
import json
from math import isclose
from pathlib import Path
import re
from statistics import mean
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from endogen.preservation import decompose, validate_donor
from tools.replay02 import EVIDENCE as PRIOR, check, recount

HERE = ROOT / "evidence/v0.3.0"
TRACE_HASH = "5e100913819b0e698a6117d76bc5066d1c0a213c8bbe84dba5f1ffd21f2cf5a7"
LIMIT = 0.25


def direct(z, other, y):
    """Independent float64 calculation with NumPy. No Torch or diagnostic outputs."""
    z, other = (np.asarray(x, dtype=np.float64) for x in (z, other))
    check(z.ndim == 1 and z.shape == other.shape and 0 <= y < z.size, "Logit shape")
    check(np.isfinite(z).all() and np.isfinite(other).all(), "Nonfinite logits")

    def logp(x):
        shifted = x - x.max()
        return shifted - np.log(np.exp(shifted).sum())

    lp, lq = logp(z), logp(other)
    prob = np.exp(lp)
    delta = other - z
    return dict(before_nll=float(-lp[y]), after_nll=float(-lq[y]),
                excess=float(lp[y] - lq[y]), kl_pq=float(np.sum(prob * (lp - lq))),
                expected_change=float(np.sum(prob * delta)), target_change=float(delta[y]),
                changed_top=bool(z.argmax() != other.argmax()))


def get_vector(folder, key, size):
    check(isinstance(key, str) and re.fullmatch("[a-f0-9]{64}", key), "Vector key")
    with gzip.open(folder / "vectors" / (key + ".f32.gz"), "rb") as f:
        data = f.read(4 * size + 1)
    check(len(data) == 4 * size and hashlib.sha256(data).hexdigest() == key, "Vector bytes")
    a = np.frombuffer(data, dtype="<f4")
    check(np.isfinite(a).all(), "Nonfinite receipt")
    return a


def verify_metrics(z, changed, y, row):
    independent = direct(z, changed, y)
    for name, value in independent.items():
        check(abs(row[name] - value) <= 1e-9, "Independent logit mismatch " + name)
    return decompose(row)


def verify_addition(folder, h, key, declared, actual):
    d = get_vector(folder, key, 2048)
    for v, scalar in ((d, declared), ((h + d) - h, actual)):
        check(scalar > 0 and isclose(float(np.linalg.norm(v.astype(float))), scalar, rel_tol=2e-6),
              "Displacement norm drift")


def summarize(rows):
    return {k: mean(r[k] for r in rows) for k in
            ("before_nll", "after_nll", "excess", "kl", "target_term", "changed_top")}


def scores(row):
    x = decompose(row)
    if "integral" in row:
        check(abs(row["integral"] - x["kl"]) <= 1e-7, "KL integral discrepancy")
    return dict(**x, before_nll=row["before_nll"], after_nll=row["after_nll"],
                changed_top=int(row["changed_top"]))


def verify_second(folder, r, sources, base, h):
    expected = ("initial", "latest") if r["case"] == 0 else ("other", "retained")
    probes = iter(r["second"])
    pairs = []
    for case in expected:
        src = sources[case]
        expected_count = 2 if len(src["target"]) > 1 else 0
        check(len(src["second"]) == expected_count, "Missing or extra second position")
        if not expected_count:
            continue
        item = dict(group=r["group"], case=case, different=src["second"][0] != src["second"][1])
        for arm, key in zip(("repaired", "raw"), src["second"], strict=True):
            probe = next(probes, None)
            check(probe and (probe["case"], probe["arm"]) == (case, arm), "Wrong second pairing")
            declared = src["diagnostics"][1][arm + "_norm"]
            validate_donor(dict(donor_sha256=key, donor_norm=declared), probe)
            verify_addition(folder, h, key, declared, probe["actual_norm"])
            changed = get_vector(folder, probe["logits"], base.size)
            verify_metrics(base, changed, r["target"], probe["metrics"])
            item[arm] = scores(probe["metrics"])
        pairs.append(item)
    check(next(probes, None) is None, "Extra second probe")
    return pairs


def endpoints(values):
    # Exact enumeration of ordered resamples of the context means.
    n = len(values)
    draws = [mean(x) for x in itertools.product(values, repeat=n)]
    return [float(x) for x in np.quantile(draws, [.025, .975], method="inverted_cdf")]


def analyze(folder, archived=False):
    data = (folder / "trace.jsonl").read_bytes()
    if archived:
        check(hashlib.sha256(data).hexdigest() == TRACE_HASH, "Unexpected archive")
    counts = recount(folder)
    rows = list(map(json.loads, data.splitlines()))
    ref = list(map(json.loads, (PRIOR / "trace.jsonl").read_bytes().splitlines()))
    check(hashlib.sha256((PRIOR / "trace.jsonl").read_bytes()).hexdigest() == TRACE_HASH,
          "Historical reference drift")
    groups, primary, extras = [], [], []
    for group in range(3):
        stream = [x for x in rows if x.get("group") == group]
        sources = {x["case"]: x for x in stream if x["kind"] == "recall"}
        prose = [x for x in stream if x["kind"] == "prose"]
        old = [x for x in ref if x.get("group") == group and x["kind"] == "prose"]
        for i, (r, pre) in enumerate(zip(prose, old, strict=True)):
            donor = sources[("initial", "other")[i]]
            for prefix in ("", "raw_"):
                validate_donor(donor, r, prefix)
                check(pre[prefix+"donor_sha256"] == r[prefix+"donor_sha256"], "Changed frozen donor")
            check(r["donor_sha256"] == r["raw_donor_sha256"] and r["raw_forced"] == r["forced"],
                  "Historical first-position equality lost")
            base_top = r["base_top"]
            check(r["reply"]["tokens"] == [base_top], "Fallback winner changed")
            check(r["forced"]["changed_top"] == (r["forced_top"] != base_top), "Wrong forced top")
            if not archived:
                keys = r["vectors"]
                base = get_vector(folder, keys["base"], 248320)
                h = get_vector(folder, keys["recipient"], 2048)
                check(base.argmax() == base_top, "Wrong baseline winner")
                for arm in ("automatic", "forced", "raw_forced"):
                    a = get_vector(folder, keys[arm], base.size)
                    verify_metrics(base, a, r["target"], r[arm])
                    if arm == "automatic":
                        check(float(np.abs(a-base).max()) == r["max_auto_error"], "Fallback mismatch")
                    else:
                        prefix = "raw_" if arm == "raw_forced" else ""
                        k = keys[prefix+"donor"]
                        check(k == r[prefix+"donor_sha256"] and a.argmax() == r[arm+"_top"],
                              "Wrong donor or forced winner")
                        verify_addition(folder, h, k, r[prefix+"donor_norm"], r[prefix+"actual_norm"])
                    for field in ("before_nll", "after_nll", "excess", "kl_pq"):
                        check(abs(r[arm][field] - pre[arm][field]) <= 1e-6, "First-position drift")
                extras.extend(verify_second(folder, r, sources, base, h))
            primary.append(scores(r["forced"]))
            scores(r["automatic"])
        groups.append(dict(group=group, forced=summarize(primary[-2:]),
                           automatic=summarize([scores(x["automatic"]) for x in prose])))
    active = sum(x["reply"]["active"] for x in rows if x["kind"] == "recall")
    false = sum(x["reply"]["active"] for x in rows if x["kind"] == "prose")
    arm = counts["arms"]["repaired"]
    primary_bounds = endpoints([g["forced"]["excess"] for g in groups])
    result = dict(suite="v0.2 archive" if archived else "v0.3 fixed repeat", contexts=groups,
                  independent_contexts=3, new_contexts=0, forced=summarize(primary),
                  max_identity_error=max(abs(x["residual"]) for x in primary),
                  descriptive_context_interval=primary_bounds,
                  first_position_above_limit=primary_bounds[1] > LIMIT,
                  functional_pass=bool(counts["smoke_pass"] and active == arm["exact"] == 12
                                       and false == 0 and counts["arms"]["raw"]["exact"] == 9
                                       and counts["arms"]["untouched"]["prefix"] == 0),
                  hits_activated=active, prose_activated=false, scientific="HOLD", counts=counts)
    if not archived:
        check(len(extras) == 11, "Incomplete secondary comparison")
        result["second_positions"] = extras
        for name, subset in (("all_second", extras), ("changed_second", [x for x in extras if x["different"]])):
            context = []
            for g in range(3):
                paired = [x for x in subset if x["group"] == g]
                if paired:
                    context.append(dict(group=g, n=len(paired), **{
                        a: summarize([x[a] for x in paired]) for a in ("raw", "repaired")}))
            check(bool(context), "Lost changed-position control")
            result[name] = dict(contexts=context, equal_context={
                a: summarize([x[a] for x in context]) for a in ("raw", "repaired")})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", help="Only inspect the v0.2 scalar archive")
    parser.add_argument("--source", type=Path, help="Inspect a new local smoke directory")
    parser.add_argument("--json", action="store_true", help="Print detailed diagnostics")
    args = parser.parse_args()
    if args.archive and args.source:
        parser.error("Use one source")
    result = analyze(PRIOR if args.archive else (args.source or HERE), args.archive)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        counts = result["counts"]
        print(result["suite"], "— functional", "PASS" if result["functional_pass"] else "FAIL",
              "— scientific HOLD")
        print("Exact / lengths", counts["arms"]["repaired"]["exact"],
              counts["arms"]["repaired"]["length"], "of 12")
        print("Positive activations", result["hits_activated"], "of 12 | abstentions",
              counts["abstentions"], "of 12 | prose activations", result["prose_activated"], "of 6")
        print("Context   auto excess   forced excess    KL    target term (nats)")
        for g in result["contexts"]:
            x = g["forced"]
            print(f"{g['group']:>7} {g['automatic']['excess']:>13.6f} {x['excess']:>15.6f}"
                  f" {x['kl']:>9.6f} {x['target_term']:>11.6f}")
        print("Mean forced excess", round(result["forced"]["excess"], 6),
              "| historical ceiling", LIMIT, "| prior contexts only")
        if not args.archive:
            x = result["changed_second"]["equal_context"]
            print("Changed second-position exposure, old and current excess",
                  round(x["raw"]["excess"], 6), round(x["repaired"]["excess"], 6))
    if not result["functional_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
