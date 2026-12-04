"""Historical first-writer information audit. Standard library only."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path

COMMIT = "ac96b39b1ef915cc5f0f3be68c625842a70d141a"
MANIFEST = "d49828ed73f16105ff086f3e738c77cb172ea2bf67110de91ee25144fb977177"
CACHE = Path(__file__).resolve().parents[1] / "evidence/information.json"
STAGES = {"deposit": 131072, "pooled_direction": 2048}
K = 32


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fano(accuracy, classes=K):
    """Uniform-class plug-in, in bits. Accuracy must come from the full task."""
    check(classes >= 2 and 0 <= accuracy <= 1, "Invalid Fano input")
    error = 1 - accuracy
    entropy = -sum(p * math.log2(p) for p in (accuracy, error) if p)
    return max(0., math.log2(classes) - entropy - error * math.log2(classes - 1))


def bootstrap(strata):
    """Exact multinomial bootstrap of context sums, resampling within replicates.

    Input is a list of lists. Every element of an inner list is the sum of
    two paired lane outcomes. Never resample those lanes independently.
    """
    mass = Counter({0: 1})
    n = 0
    for contexts in strata:
        check(len(contexts) > 0, "No contexts")
        atoms = Counter(contexts)
        n += 2 * len(contexts)
        for _ in contexts:
            new = Counter()
            for partial, count in mass.items():
                for score, frequency in atoms.items():
                    new[partial + score] += count * frequency
            mass = new

    def quantile(numerator):
        cumulative = 0
        for value, frequency in sorted(mass.items()):
            cumulative += frequency
            if 40 * cumulative >= numerator * sum(mass.values()):
                return value / n
        raise ValueError("Missing bootstrap mass")
    return [quantile(1), quantile(39)]


def check_alphabet(rows, labels):
    check(Counter(r["cue_id"] for r in rows) == Counter(labels) and len(set(labels)) == K
          and len(rows) == K, "Expected one example per class")


def panels(design, rows, calibration):
    keyed = design["keyed"]
    check(len(keyed) == len(rows) == 128, "Unexpected archive census")
    for original, row in zip(keyed, rows, strict=True):
        check(all(row[k] == value for k, value in original.items()), "Archive trial drift")
        check(row["history"][1:3] == [100, row["cue_id"]], "Incorrect keyed target")
    result = {}
    for domain in ("familiar", "unseen"):
        result[domain] = {}
        for rep in ("A", "B"):
            def current(r):
                return r["domain"] == domain and r["replicate"] == rep

            start = 0 if domain == "familiar" else (16384 if rep == "A" else 16416)
            labels = range(start, start + K)
            trials = list(filter(current, rows))
            check_alphabet(trials, labels)
            refs = defaultdict(list)
            for ref in filter(current, design["references"]):
                refs[ref["ref_id"]].append(ref)
            check(len(refs) == 3 and Counter(group[0]["role"] for group in refs.values())
                  == {"prototype": 2, "calibration": 1}, "Missing enrollment")
            for group in refs.values():
                check_alphabet(group, labels)
            for stage, width in STAGES.items():
                reader, = [r for r in calibration["readers"] if current(r) and r["stage"] == stage]
                check(reader["feature_width"] == width and
                      {r["ref_id"] for r in reader["references"]} == set(refs), "Reader drift")
            groups = defaultdict(list)
            for row in trials:
                groups[row["context_id"]].append(row)
                for stage in STAGES:
                    for arm in ("own", "swapped", "zero"):
                        check(row["stages"][stage][arm]["c"] in labels, "Unknown predicted class")
            check(len(groups) == 16, "Wrong context count")
            for a, b in groups.values():
                check(a["donor_trial_id"] == b["trial_id"] and b["donor_trial_id"] == a["trial_id"]
                      and {a["lane"], b["lane"]} == {0, 1}
                      and a["history"][:2] + a["history"][3:] == b["history"][:2] + b["history"][3:],
                      "Twin mismatch")
            result[domain][rep] = list(groups.values())
    def neutral(row):
        return row["history"][0], row["history"][3]
    contexts = {neutral(row) for row in keyed}
    reference_ids = {token for row in design["references"] for token in neutral(row)}
    evaluation_ids = {token for pair in contexts for token in pair}
    check(len(contexts) == 32 and len(evaluation_ids) == 64 and len(reference_ids) == 12
          and not reference_ids.intersection(evaluation_ids), "Neutral identity reuse")
    return result


def summarize(strata):
    def score(row, stage, arm="own"):
        return int(row["stages"][stage][arm]["c"] == row["cue_id"])

    rows = [r for section in strata for pair in section for r in pair]
    n = len(rows)
    result = dict(contexts=n // 2, trials=n, distinct_cue_ids=len({r["cue_id"] for r in rows}),
                  classes_per_replication=K, trials_per_class_per_replication=1)
    for stage in STAGES:
        counts = {arm: sum(score(row, stage, arm) for row in rows) for arm in ("own", "swapped", "zero")}
        acc = counts["own"] / n
        lo, hi = bootstrap([[sum(score(r, stage) for r in pair) for pair in section]
                            for section in strata])
        # Range of the function over the interval. Its minimum occurs at chance.
        floor = 0. if lo <= 1/K <= hi else min(fano(lo), fano(hi))
        result[stage] = dict(counts, accuracy=acc, context_interval95=[lo, hi],
                             fano_plugin_bits=round(fano(acc), 12),
                             fixed_prior_sensitivity_bits=[round(floor, 12), round(max(fano(lo), fano(hi)), 12)])
    diff = [[sum(score(r, "pooled_direction") - score(r, "deposit") for r in pair)
             for pair in section] for section in strata]
    result["paired_accuracy_gain"] = dict(mean=sum(map(sum, diff)) / n, context_interval95=bootstrap(diff))
    return result


def recount(root):
    source = root / "evidence/first_writer_v1_3"
    manifest = (source / "archive_sha256.json").read_bytes()
    check(sha256(manifest).hexdigest() == MANIFEST, "Unknown v1.3 manifest")
    hashes = json.loads(manifest)
    inputs = {}
    for name in ("panels.json", "writer_predictions.jsonl", "calibration.json"):
        data = (source / name).read_bytes()
        check(sha256(data).hexdigest() == hashes[name], "Input integrity error")
        inputs[name] = data
    cal = json.loads(inputs["calibration.json"])
    check(cal["panel_sha256"] == hashes["panels.json"], "Wrong panel for enrollment")
    grid = panels(json.loads(inputs["panels.json"]),
                  [json.loads(row) for row in inputs["writer_predictions.jsonl"].splitlines()], cal)
    results = {}
    for domain, pairs in grid.items():
        results[domain] = {rep: summarize([value]) for rep, value in pairs.items()}
        results[domain]["pooled"] = summarize([pairs["A"], pairs["B"]])
    return dict(source_commit=COMMIT, archive_manifest_sha256=MANIFEST,
                input_sha256={name: hashes[name] for name in inputs},
                scope="Historical enrolled first-write diagnostics conditional on replication. No native inference.",
                limits="Fixed-prior Fano plug-ins and cluster sensitivity only. No population information guarantee.",
                chance=1/K, conditional_entropy_bits=math.log2(K), domains=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iwt", type=Path, help="IWT checkout with the pinned v1.3 archive")
    parser.add_argument("--print-json", action="store_true")
    args = parser.parse_args()
    result = recount(args.iwt)
    if args.print_json:
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    else:
        check(result == json.loads(CACHE.read_bytes()), "Information receipt changed")
        print("Historical first-write receipt verified. Population information remains unqualified.")


if __name__ == "__main__":
    main()
