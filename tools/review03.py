"""Post-run failure analysis only. The registered verifier must still reject the run."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.lab03 import (HERE, PRIOR, analyze, check, get_vector, recount, summarize,
                         validate_donor, verify_addition, verify_metrics)


def integrated_kl(z, q, order):
    """Gauss-Legendre check using direct centered second moments in float64."""
    x, w = np.polynomial.legendre.leggauss(order)
    z = np.asarray(z, dtype=np.float64)
    change = np.asarray(q, dtype=np.float64) - z
    result = 0.
    for t, weight in zip((1+x)/2, w/2, strict=True):
        logits = z + t*change
        p = np.exp(logits - logits.max())
        p /= p.sum()
        variance = np.sum(p*(change - np.sum(p*change))**2)
        result += weight * (1-t) * variance
    return float(result)


def report(folder):
    try:
        analyze(folder)
    except ValueError as error:
        if str(error) != "KL integral discrepancy":
            raise
        rejection = str(error)
    else:
        raise ValueError("Expected the recorded rejection. Review the supplied evidence.")
    historical = analyze(PRIOR, archived=True)
    counts = recount(folder)
    rows = list(map(json.loads, (folder / "trace.jsonl").read_bytes().splitlines()))
    old = list(map(json.loads, (PRIOR / "trace.jsonl").read_bytes().splitlines()))
    old_prose = [r for r in old if r["kind"] == "prose"]
    prose = [r for r in rows if r["kind"] == "prose"]
    sources = {(r["group"], r["case"]): r for r in rows if r["kind"] == "recall"}
    failures, pairs, metrics = [], [], []

    def audit(base, key, y, row, name):
        changed = get_vector(folder, key, base.size)
        values = verify_metrics(base, changed, y, row)
        if "integral" in row:
            diff = abs(values["kl"] - row["integral"])
            check(abs(diff - row["integral_error"]) < 1e-10, "Wrong integration error")
            if diff > 1e-7:
                # Diagnostic refinement only. No substitution in the frozen check.
                errors = {str(n): abs(integrated_kl(base, changed, n) - values["kl"])
                          for n in (32, 64, 128)}
                check(abs(diff - errors["32"]) < 1e-9, "Cannot reproduce quadrature failure")
                failures.append(dict(probe=name, observed=diff, recomputed=errors,
                                     kl=values["kl"], ceiling=1e-7))
        values.update(before_nll=row["before_nll"], after_nll=row["after_nll"],
                      changed_top=int(row["changed_top"]))
        metrics.append(values)
        return values

    for r, previous in zip(prose, old_prose, strict=True):
        g, idx, y = r["group"], r["case"], r["target"]
        check((g, idx, y) == (previous["group"], previous["case"], previous["target"]), "Pair drift")
        keys = r["vectors"]
        base = get_vector(folder, keys["base"], 248320)
        h = get_vector(folder, keys["recipient"], 2048)
        check(base.argmax() == r["base_top"] and r["reply"]["tokens"] == [r["base_top"]],
              "Base winner drift")
        first, next_case = ("initial", "latest") if idx == 0 else ("other", "retained")
        src = sources[g, first]
        for arm in ("automatic", "forced", "raw_forced"):
            a = get_vector(folder, keys[arm], base.size)
            if arm == "automatic":
                check(float(np.abs(a-base).max()) == r["max_auto_error"], "Fallback mismatch")
            else:
                prefix = "raw_" if arm == "raw_forced" else ""
                validate_donor(src, r, prefix)
                k = keys[prefix+"donor"]
                check(k == previous[prefix+"donor_sha256"] == r[prefix+"donor_sha256"] and
                      a.argmax() == r[arm+"_top"], "First-position mismatch")
                verify_addition(folder, h, k, r[prefix+"donor_norm"], r[prefix+"actual_norm"])
            audit(base, keys[arm], y, r[arm], [g, idx, arm])
            for field in ("before_nll", "after_nll", "excess", "kl_pq"):
                check(abs(r[arm][field] - previous[arm][field]) <= 1e-6, "Primary drift")
        check(r["forced"] == r["raw_forced"], "First-position readers diverge")
        probes = iter(r["second"])
        for case in (first, next_case):
            src = sources[g, case]
            check(len(src["second"]) == (2 if len(src["target"]) > 1 else 0), "Missing second")
            if not src["second"]:
                continue
            pair = dict(group=g, case=case, different=src["second"][0] != src["second"][1])
            for arm, k in zip(("repaired", "raw"), src["second"], strict=True):
                entry = next(probes, None)
                check(entry and (entry["case"], entry["arm"]) == (case, arm), "Secondary pair drift")
                declared = src["diagnostics"][1][arm+"_norm"]
                validate_donor(dict(donor_sha256=k, donor_norm=declared), entry)
                verify_addition(folder, h, k, declared, entry["actual_norm"])
                pair[arm] = audit(base, entry["logits"], y, entry["metrics"], [g, case, arm])
            pairs.append(pair)
        check(next(probes, None) is None, "Extra second-position donor")
    check(len(pairs) == 11 and len(metrics) == 40 and failures, "Review coverage mismatch")
    grouped = {}
    for name, selection in (("all", pairs), ("changed", [p for p in pairs if p["different"]])):
        contexts = {}
        for g in sorted({p["group"] for p in selection}):
            same = [p for p in selection if p["group"] == g]
            contexts[str(g)] = {arm: summarize([p[arm] for p in same]) for arm in ("raw", "repaired")}
        grouped[name] = dict(n=len(selection), contexts=contexts, equal_context={
            arm: summarize([v[arm] for v in contexts.values()]) for arm in ("raw", "repaired")})
    return dict(functional_pass=False, release="HOLD", scientific="HOLD", rejection=rejection,
                independent_contexts=3, new_contexts=0, counts=counts, failures=failures,
                original_contexts=historical["contexts"], comparisons=len(metrics),
                max_identity_error=max(abs(x["residual"]) for x in metrics),
                positives_active=sum(r["reply"]["active"] for r in sources.values()),
                prose_activated=sum(r["reply"]["active"] for r in prose),
                secondary=grouped, pairs=pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=HERE)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = report(args.source)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        print("Release HOLD | scientific HOLD |", result["rejection"])
        print("Direct comparisons", result["comparisons"], "| failed integrations", len(result["failures"]))
        counts = result["counts"]
        print("Native exact / stopping", counts["arms"]["repaired"]["exact"],
              counts["arms"]["repaired"]["length"], "of 12 | untouched prefixes",
              counts["arms"]["untouched"]["prefix"], "of 12")
        print("Hits activated", result["positives_active"], "| abstained", counts["abstentions"],
              "| ordinary activations", result["prose_activated"])
        for arm in ("automatic", "forced"):
            row = counts["prose"][arm]
            print(arm, "excess / KL", row["excess"], row["kl_pq"])
        print("Three reused contexts | zero fresh | historical ceiling 0.25 nats")
        for failure in result["failures"]:
            print(failure)
        for name, values in result["secondary"].items():
            print(name, "second donors, context means, old and current",
                  *[values["equal_context"][a]["excess"] for a in ("raw", "repaired")])
