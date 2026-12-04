"""Independent v0.4 recount and integrity verification. No Torch, model or active bank."""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
from statistics import mean, median
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np

from tools.lab03 import HERE as OLD, get_vector, check, endpoints, verify_addition
from tools.panel04 import PANEL, PROMPTS, CASES, form, sequence
from tools.precision04 import verify, archive, FIELDS, ERRORS
from tools.replay03 import FIRST, REFERENCE, comparable

HOLD = "50765afd34b6f480680a424577b07b8e67a96fc3"
FREEZE = "f36492597c97693b6d7a9f59b9e23de4e9f1a155"
WORKER = "a8c1d1ea5627415a0f42dbddd65c77331f460e1b"
CURRENT = ROOT / "evidence/v0.4.0"


def git(*args, data=None):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], input=data)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def history():
    """Earlier manifests bind documentation and source to their own commit."""
    for commit, file in ((FIRST, "evidence/sha256.json"), (REFERENCE, "evidence/v0.2.0/sha256.json"),
                         (HOLD, "evidence/v0.3.0/sha256.json")):
        pinned = git("show", commit + ":" + file)
        check(pinned == (ROOT / file).read_bytes(), "Historical manifest changed")
        entries = json.loads(pinned)
        keys = "".join(commit + ":" + path + "\n" for path in entries)
        stream = io.BytesIO(git("cat-file", "--batch", data=keys.encode()))
        for path, digest in entries.items():
            meta = stream.readline().split()
            check(len(meta) == 3 and meta[1] == b"blob", "Historical blob missing")
            check(sha(stream.read(int(meta[2]))) == digest and stream.read(1) == b"\n", "Blob drift")
            if path.startswith("evidence/") or (commit == REFERENCE and path.startswith("endogen/")
                    and path not in ("endogen/cli.py", "endogen/__init__.py")):
                check(sha((ROOT / path).read_bytes()) == digest, "Changed historical evidence or reader")
    check(git("rev-parse", FREEZE+"^").decode().strip() == HOLD, "Wrong freeze parent")
    check(git("rev-parse", WORKER + "^").decode().strip() == FREEZE, "Changed worker history")
    git("merge-base", "--is-ancestor", WORKER, "HEAD")
    check(not git("diff","--name-only",WORKER,"--","tools/smoke04.py","tests/test_preload04.py",
                  "docs/PRELOAD04.md","evidence/v0.4.0/preload.json"), "Changed worker or startup record")
    files = ["docs/PROTOCOL04.md", "tools/precision04.py", "tools/panel04.py",
             "endogen/ask.py", "endogen/cli.py", "tools/bug2eval04.py", "evidence/bug2eval04",
             "tools/smoke03.py", "tools/smoke02.py", "tools/smoke.py", "tests/test_panel04.py",
             "tests/test_precision04.py", "tests/test_ask04.py", "tests/test_bug2eval04.py"]
    check(not git("diff", "--name-only", FREEZE, "--", *files), "Frozen protocol changed")


def reference(rows):
    old = list(map(json.loads, (OLD/"trace.jsonl").read_bytes().splitlines()))
    check([r["kind"] for r in rows[:8]] == ["load", "reset"] + ["historical"]*6, "Missing controls")
    check(all(rows[0][key] == old[0][key] for key in ("model", "library", "gate", "metric", "threads"))
          and rows[0]["frozen"], "Frozen asset mismatch")
    reset = rows[1]
    check(reset["status"] == "PASS" and reset["reference_frames_valid"]
          and reset["full_vocabulary_size"] == 248320 and len(reset["history_comparisons"]) == 2
          and reset["between_histories_max_logit_difference"] <= .001
          and all(v["trace_valid"] and v["same_unrestricted_winner"] and
                  max(v["max_logit_error"], v["attention_max_error"], v["convolution_max_error"]) <= .001
                  for v in reset["history_comparisons"]), "Reset drift")
    for r, prev in zip(rows[2:8], [v for v in old if v["kind"] == "prose"], strict=True):
        check((r["group"], r["case"]) == (prev["group"], prev["case"]) and
              r["donor"] == prev["donor_sha256"] == prev["vectors"]["donor"] and
              r["norm"] == prev["donor_norm"] > 0 and math.isclose(r["actual"],r["norm"],rel_tol=.001)
              and max(r["errors"]["base"], r["errors"]["forced"]) <= .001, "Fixed donor drift")
    return max(max(r["errors"].values()) for r in rows[2:8])


def streams(rows):
    """Check each transition including state continuity through every reopen."""
    check(len(rows) == 54, "Incomplete paired panel")
    for g in (0, 1):
        state = undo = None
        statuses = 0
        stream = [r for r in rows if r["group"] == g]
        for r, (kind, label) in zip(stream, sequence(g), strict=True):
            if kind == "open":
                check(r["kind"] == "open" and re.fullmatch("[0-9a-f]{64}", r["state"])
                      and state in (None, r["state"]), "Reload changed bytes")
                state = r["state"]
                continue
            check(r["before"] == state, "State continuity")
            if kind in ("recall", "chat", "prose"):
                check(r["kind"] == kind and r.get("case", r.get("prompt")) == label and
                      r["after"] == state == r.get("mid", state), "Read mutated state or wrong order")
                continue
            reply = r["reply"]
            check(r["kind"] == "op" and (r["line"], reply["status"]) == (label, kind), "Wrong operation")
            if kind in ("taught", "replaced", "forgotten", "rolled_back"):
                check(state != r["after"], "Write did not commit")
                if kind == "replaced":
                    undo = state
                if kind == "rolled_back":
                    check(r["after"] == undo, "Rollback did not restore original bank")
            else:
                check(r["after"] == state, "Unexpected mutation")
            if kind == "abstain":
                check(not reply["active"] and reply["tokens"] == [], "False read")
            if kind == "ok":
                check(reply["capacity"] == 61 and reply["state_bytes"] == 515684 and
                      (reply["facts"], reply["slots"], reply["disk_bytes"]) ==
                      ((2,4,1031449) if not statuses else (1,2,515765)), "State accounting")
                statuses += 1
            state = r["after"]


def recall(rows):
    marks = []
    for r in (x for x in rows if x["kind"] == "recall"):
        g, i = r["group"], CASES.index(r["case"])
        key, token, answer, target = PANEL[g][(0,1,2,1)[i]]
        live, prev = r["reply"], r["baseline"]
        check(r["line"] == form(key, (i+g)%2) and r["canonical"] == f"/query {key} color"
              and r["query"] == [6171, token, 2002, 1829, 869], "Question mismatch")
        check(live["active"] and prev["active"] and len(r["controls"]["untouched"]) == 4,
              "Missing active or unassisted response")
        exact = live["tokens"] == target and live["text"] == answer
        match = (prev["tokens"] == live["tokens"] and prev["steps"] == live["steps"]
                 and r["donors"] == r["original"] and prev["text"] == live["text"])
        stop = [s["stop"] for s in live["steps"]] == [False, True] and len(live["tokens"]) == 2
        marks.append(dict(group=g, case=r["case"], exact=exact, previous=prev["tokens"] == target,
                          paired=match, stop=stop, untouched=r["controls"]["untouched"][:2] == target,
                          raw=r["controls"]["raw"] == target, B_gate=r["controls"]["B_gate"] == target))
    return marks

def summarize(items, fields):
    ctx = [{k: mean(float(r[k]) for r in items if r["group"] == g) for k in fields}
           for g in (0, 1)]
    return dict(n=len(items), contexts=ctx, equal_context={k:mean(x[k] for x in ctx) for k in fields},
                descriptive95={k:endpoints([x[k] for x in ctx]) for k in fields})


def distributions(folder, rows):
    sources = {(r["group"],r["case"]): r for r in rows if r["kind"] == "recall"}
    scores, used = [], set()

    def vector(key, size=248320):
        used.add(key)
        return get_vector(folder, key, size)

    def evaluate(arm, key, metrics, case):
        z = vector(key)
        score = verify(base, z, y)
        score["torch_error"] = max(abs(score[k]-metrics[k]) for k in FIELDS)
        check(score["changed_top"] == metrics["changed_top"], "Winner-change mismatch")
        scores.append(dict(group=g, prompt=j, arm=arm, source=case, **score))

    for r in rows:
        if r["kind"] == "chat":
            check(not r["reply"]["active"] and r["reply"]["tokens"] == r["untouched"]
                  and len(r["untouched"]) == len(r["errors"]) == 2 and max(r["errors"]) <= .001,
                  "Unmarked chat drift")
        if r["kind"] != "prose":
            continue
        g, j, y = r["group"], r["case"], r["target"]
        check((r["prompt"], y) == PROMPTS[2*g+j], "Prose target drift")
        base, auto = vector(r["base"]), vector(r["automatic"])
        check(not r["reply"]["active"] and r["reply"]["tokens"] == [int(base.argmax())]
              and base.argmax() == auto.argmax() and np.max(np.abs(base-auto)) <= .001, "Prose drift")
        evaluate("automatic", r["automatic"], r["metrics"], "none")
        h = vector(r["recipient"], 2048)
        a, b = ("initial", "latest") if j == 0 else ("other", "retained")
        for probe, (name, pos) in zip(r["probes"], ((a,0), (a,1), (b,1)), strict=True):
            src = sources[g,name]
            key = src["donors"][pos]
            check((probe["source"],probe["position"],probe["donor"]) == (name,pos,key)
                  and key == src["original"][pos], "Forced source drift")
            used.add(key)
            n = src["norms"][pos]
            check(n > 0 and math.isclose(n,probe["actual"],rel_tol=.001), "Inactive donor")
            verify_addition(folder, h, key, n, probe["actual"])
            evaluate("first" if not pos else "second", probe["logits"], probe["metrics"], name)
    for src in sources.values():
        for key, norm in zip(src["donors"],src["norms"],strict=True):
            d = vector(key,2048)
            check(norm > 0 and math.isclose(norm,float(np.linalg.norm(d.astype(float))),rel_tol=2e-6),
                  "Invalid displacement receipt")
    check({x.name for x in (folder/"vectors").iterdir()} == {key + ".f32.gz" for key in used},
          "Unknown or missing vector")
    return scores


def recount(folder):
    rows = list(map(json.loads, (folder/"trace.jsonl").read_bytes().splitlines()))
    resource = json.loads((folder/"resource.json").read_bytes())
    startup = json.loads((CURRENT/"preload.json").read_bytes())
    check(startup["exit_code"] == 1 and 0 < startup["wall_seconds"] <= 7 and
          startup["wall_seconds"] + resource["wall_seconds"] <= 600, "Combined worker budget")
    check(resource["exit_code"] == 0 and resource["reason"] == "exit" and rows[-1]["kind"] == "closed"
          and 0 < resource["wall_seconds"] <= resource["limit_seconds"] == 593
          and 2_034_237_440 <= resource["peak_tree_rss_bytes"] <= resource["limit_bytes"] == 48*1024**3,
          "Incomplete worker or invalid resource measurements")
    original_error = reference(rows)
    stream = rows[8:-1]
    streams(stream)
    outcomes = recall(stream)
    scores = distributions(folder, stream)
    check(len(outcomes) == 8 and len(scores) == 16, "Incomplete outcomes")
    prior = archive()
    all_exact = all(x["exact"] and x["paired"] and x["stop"] for x in outcomes)
    precision = (prior["v04_precision_passed"] and all(
        x["passed"] and x["torch_error"] <= 1e-9 for x in scores))
    for row in outcomes:
        row["paired_delta"] = int(row["exact"]) - int(row["previous"])
    fields = ("before_nll","after_nll","excess","kl_pq","term","changed_top")
    arms = {arm: summarize([x for x in scores if x["arm"] == arm],fields)
            for arm in ("automatic","first","second")}
    timings = {k:median(r["reply"]["seconds"] for r in stream if r["kind"]==k)
               for k in ("recall","prose","chat")}
    return dict(functional=all_exact, numerical=precision, eligible=all_exact and precision,
                scientific="HOLD", historical="HOLD", contexts=2, resource=resource,
                combined_wall_seconds=resource["wall_seconds"]+startup["wall_seconds"],
                worker_cpu_seconds=rows[-1]["cpu_seconds"], median_seconds=timings,
                state_bytes=515684, absent=sum(r.get("reply",{}).get("status")=="abstain" for r in stream),
                fallback_activations=sum(r["reply"]["active"] for r in stream if r["kind"] in ("chat","prose")),
                fresh_first_upper_within_ceiling=arms["first"]["descriptive95"]["excess"][1] <= .25,
                historical_head_max_error=original_error, historical_precision=prior, outcomes=outcomes,
                recall=summarize(outcomes,("exact","previous","paired_delta","paired","stop","untouched","raw","B_gate")),
                distributions=arms, scores=scores,
                maxima={key:max(r[key] for r in scores) for key in ERRORS + ("torch_error",)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=CURRENT)
    parser.add_argument("--history", action="store_true", help="Verify Git history and release manifests")
    parser.add_argument("--json", action="store_true", help="Print measurements for a new run")
    args = parser.parse_args()
    if args.history:
        history()
    result = recount(args.source)
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        manifest = json.loads((CURRENT/"sha256.json").read_bytes())
        for path, digest in manifest.items():
            target = (ROOT/path).resolve()
            check(target.is_relative_to(ROOT) and sha(target.read_bytes()) == digest,
                  "Artifact drift " + path)
        check(comparable(json.loads(json.dumps(result)),json.loads((CURRENT/"summary.json").read_bytes())),
              "Recount drift")
        print("Functional", result["functional"], "| precision", result["numerical"],
              "| historical v0.3 HOLD | scientific HOLD")
        print("Native exact", sum(x["exact"] for x in result["outcomes"]), "/ 8 | two fresh streams")
        for arm, row in result["distributions"].items():
            print(arm, "excess / KL", row["equal_context"]["excess"], row["equal_context"]["kl_pq"])
    if not result["eligible"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
