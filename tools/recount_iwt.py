"""Check the published IWT v3.3 reference cache without importing IWT or Qwen."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean

COMMIT = "76a3f7ada1cb43a47e0bb6ac83530835dbece526"
MANIFEST = "83be8aff9908d411027be0af1af7e1fc8d2484780497a39a55b7121a2b3e40c4"
CACHE = Path(__file__).resolve().parents[1] / "evidence/iwt-reference.json"
ARMS = ("raw", "v26", "v32", "candidate")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"Hash mismatch in {path.name}")
    return data


def trace(row):
    steps = row["active_steps"]
    require(1 <= len(steps) <= 4 and row["active"] == [s["winner"] for s in steps],
            "Unverified native output")
    require(row["abstain"] == (not steps[0]["active"]), "Activation mismatch")
    for i, step in enumerate(steps):
        terminal = i == 3 or (step["active"] and step["stop"] > 0)
        require(terminal == (i == len(steps) - 1), "Invalid stop or overrun")
    return None if row["abstain"] else row["active"]


def address(row):
    return tuple(row[k] for k in ("split", "seed", "group", "task", "a", "q"))


def count(rows):
    by_id = {address(r): r for r in rows}
    require(len(rows) == len(by_id), "Duplicate trial")
    outputs = {k: trace(r) for k, r in by_id.items()}
    result = dict(n=len(rows), exact=0, right_length=0, swapped=0, disabled=0, reset=0)
    for key, r in by_id.items():
        target = r["target"]
        other = (*key[:4], 1-key[4], key[5])
        require(r["query"] == by_id[other]["query"] and target != by_id[other]["target"],
                "Invalid reciprocal swap")
        require(r["empty_verified"] and r["reset_verified"] and r["zero"] == r["reset"]
                and r["zero"] == [s["winner"] for s in r["zero_steps"]], "Invalid reset")
        result["exact"] += outputs[key] == target
        result["right_length"] += len(outputs[key] or []) == len(target)
        result["swapped"] += outputs[other] == target
        result["disabled"] += r["zero"] == target
        result["reset"] += r["reset"] == target
    return result


def language(rows):
    def avg(field):
        return fmean(r[field] for r in rows)

    return dict(n=len(rows), base_nll=avg("base"), fresh_nll=avg("fresh"),
                automatic_nll=avg("full"), forced_nll=avg("forced"),
                automatic_excess_nll=fmean(r["full"] - r["base"] for r in rows),
                forced_excess_nll=fmean(r["forced"] - r["base"] for r in rows),
                forced_kl_base_to_forced=avg("kl"),
                automatic_routes=sum(r["routed"] for r in rows),
                forced_exposures=sum(r["injected"] for r in rows),
                forced_changed_top=sum(r["changed_top"] for r in rows))


def recount(iwt):
    source = iwt / "research/alignment-v3-3"
    hashes = json.loads(checked(source / "evidence_sha256.json", MANIFEST))
    used = {}

    def fetch(name):
        key = "results/seal/" + name
        used[name] = hashes[key]
        return checked(source / key, hashes[key])

    status = json.loads(fetch("summary.json"))
    gates = json.loads(fetch("primary.json"))
    require(status["release"] == "HOLD" and not gates["stage1"], "Unexpected historical decision")
    results = {}
    matched = None
    for arm in ARMS:
        predictions = gzip.decompress(fetch(arm + "/predictions.jsonl.gz"))
        trials = [json.loads(line) for line in predictions.splitlines()]
        primary = [r for r in trials if r["target"] is not None and not r["task"].startswith("load")]
        ordered = [json.loads(x) for x in fetch(arm + "/ordered.jsonl").splitlines()]
        prose = [json.loads(x) for x in fetch(arm + "/language.jsonl").splitlines()]
        require((len(primary), len(ordered), len(prose)) == (1632, 328, 128), "Incomplete records")
        keys = ({address(r): (r["query"], r["target"], r["zero"]) for r in primary + ordered},
                {(r["split"], r["seed"], r["index"]): (r["ids"], r["base"]) for r in prose})
        if matched is None:
            matched = keys
        require(keys == matched and len(keys[1]) == 128, "Unmatched records")
        donors = {address(r): r["active_steps"][0] for r in primary}
        for row in prose:
            i = row["index"]
            donor = donors[row["split"], row["seed"], (i % 24)//2, "reverse", i % 2, 0]
            require(row["injected"] and row["stress_delta_norm"] > 0 and
                    row["force_gain"] == donor["alpha"] > 0, "Missing forced exposure")
            if arm == "v26":
                require(row["force_background"] == donor["background"], "Wrong background")
            else:
                require(row["force_sha256"] == donor["displacement_sha256"] and
                        row["donor_norm"] == donor["delta_norm"], "Changed donor")
        strata = {}
        for split in ("A", "B"):
            for seed in (201, 202):
                k = f"{split}/{seed}"
                subset = [r for r in prose if (r["split"], r["seed"]) == (split, seed)]
                require(len(subset) == 32, "Prose census")
                estimates = language(subset)
                archived = gates["readers"][arm]["panels"][k]["language"]
                for field, key in (("forced", "forced_excess_nll"), ("kl", "forced_kl_base_to_forced"),
                                   ("full", "automatic_excess_nll")):
                    require(math.isclose(archived[field]["mean"], estimates[key], abs_tol=1e-10),
                            "Language mean changed")
                ci = archived["forced"]["ci95"]
                require((ci[1] <= .25) == archived["forced_pass"], "Historical forced gate changed")
                strata[k] = dict(estimates, archived_forced_ci95=ci, forced_pass=ci[1] <= .25)
        results[arm] = dict(primary=count(primary), ordered=count(ordered),
                            full_ordered=count([r for r in ordered if r["task"] == "ordered61"]),
                            full_singletons=count([r for r in trials if r["task"] == "load61"]),
                            prose=language(prose), prose_by_stratum=strata)
    return dict(scope="Historical IWT traces only. No ENDOGEN inference or qualification.",
                source="https://github.com/jacksonjp0311-gif/interior-web-transformer/tree/" + COMMIT,
                study="research/alignment-v3-3", manifest_sha256=MANIFEST, files_sha256=used,
                historical_status=status, independent_primary_contexts=24, distinct_prose_prompts=64,
                notes=["Recount uses archived targets and winner traces. Seeds repeat prompts.",
                       "Means are recomputed in nats. Confidence limits come from the pinned ledger.",
                       "Only forced KL is archived for these paths. Automatic KL is unmeasured.",
                       "Right length includes the four-token cap. Ordered loads share nested pools."],
                arms=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iwt", type=Path, help="Local IWT checkout at " + COMMIT)
    parser.add_argument("--print-json", action="store_true", help="Print the recount instead of comparing")
    args = parser.parse_args()
    result = recount(args.iwt)
    if args.print_json:
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    else:
        require(result == json.loads(CACHE.read_bytes()), "Reference cache mismatch")
        print("Historical IWT reference verified. Native qualification remains HOLD.")


if __name__ == "__main__":
    main()
