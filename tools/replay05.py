"""Independent v0.5 recount. No Torch, live state, model or network."""
import argparse
from collections import Counter
import io
import json
import math
import os
from pathlib import Path
import re
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np

from tools.lab03 import check, get_vector, verify_addition
from tools.panel05 import PANEL, PROMPTS, CASES, form, sequence
from tools.precision04 import verify, archive, FIELDS, ERRORS
from tools.replay04 import FIRST, REFERENCE, HOLD, git, sha, comparable, reference, summarize

BASE = "9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf"
FREEZE = "a4b8c407634d9268d6845771858682faef50ce94"
CURRENT = ROOT / "evidence/v0.5.0"


def historical_files():
    """Verify each earlier manifest against its own tree and evidence still on disk."""
    for commit, file in ((FIRST, "evidence/sha256.json"), (REFERENCE, "evidence/v0.2.0/sha256.json"),
                         (HOLD, "evidence/v0.3.0/sha256.json"), (BASE, "evidence/v0.4.0/sha256.json")):
        pinned = git("show", commit + ":" + file)
        check(pinned == (ROOT / file).read_bytes(), "Historical manifest changed")
        entries = json.loads(pinned)
        keys = "".join(commit + ":" + path + "\n" for path in entries)
        stream = io.BytesIO(git("cat-file", "--batch", data=keys.encode()))
        for path, digest in entries.items():
            meta = stream.readline().split()
            check(len(meta) == 3 and meta[1] == b"blob", "Historical blob missing")
            check(sha(stream.read(int(meta[2]))) == digest and stream.read(1) == b"\n", "Blob drift")
            if path.startswith("evidence/") or (commit == BASE and path.startswith("endogen/")
                    and path not in ("endogen/cli.py", "endogen/__init__.py",
                                     "endogen/engine.py", "endogen/relevance.py")):
                check(sha((ROOT / path).read_bytes()) == digest, "Changed historical evidence or reader")
    # Remove only the four named observer calls and their plumbing. The resulting
    # session must reproduce the pinned engine byte for byte (including comments).
    engine = (ROOT/"endogen/engine.py").read_text(encoding="utf-8")
    for n, call in ((12, "lookup(member, reason, conf, raw)"),
                    (12, "emitted(p, raw, self.rt, token, stop, conf)"),
                    (8, "address(present, reason)"), (8, "parsed(cmd.action)")):
        indent = " "*n
        hook = f"{indent}if trace is not None:\n{indent}    trace.{call}\n"
        check(engine.count(hook) == 1, "Observer drift")
        engine = engine.replace(hook, "")
    engine = engine.replace(", trace=None):", "):").replace(", observe, trace)", ", observe)")
    engine = engine.replace("cmd = parse(line, self.text)\n        result = self._run(cmd, observe)",
                            "result = self._run(parse(line, self.text), observe)")
    check(engine.encode() == git("show", BASE + ":endogen/engine.py"), "Session behavior changed")


def history():
    historical_files()
    check(git("rev-parse", FREEZE + "^").decode().strip() == BASE, "Wrong freeze parent")
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    files = ["endogen", ":!endogen/__init__.py", "docs/PROTOCOL05.md", "tools/panel05.py",
             "tools/smoke05.py", "tools/precision04.py", "tools/replay04.py", "tools/bug2eval05.py",
             "evidence/bug2eval05", "tests/test_invariants05.py", "tests/test_dialog05.py"]
    check(not git("diff", "--name-only", FREEZE, "--", *files), "Frozen protocol changed")


def stages(reply, action, address="skipped", admission="skipped", retrieval="skipped",
           expression="skipped", stopping="skipped", fallback="skipped"):
    expected = dict(parse=action, address=address, admission=admission, retrieval=retrieval,
                    expression=expression, stopping=stopping, fallback=fallback)
    check(reply["diagnostics"] == expected, "Stage mismatch for " + action)
    if expression != "native":
        check("ordinals" not in reply and not reply.get("active", False),
              "Unexpected memory expression")


def operation(reply, kind, line):
    if kind == "error":
        stages(reply, "ambiguous" if " or " in line else "unsupported")
    elif kind == "abstain":
        stages(reply, "query", "missing", "abstained", fallback="inactive")
        check(reply["reason"] == "missing" and not reply["active"] and reply["tokens"] == [],
              "False read or unrelated failure")
    elif kind == "rejected":
        duplicate = line.startswith("/teach ")
        stages(reply, "teach" if duplicate else "replace", "matched" if duplicate else "missing", kind)
        check(reply["reason"] == ("exists" if duplicate else "missing"), "Wrong rejection")
    elif kind in ("taught", "replaced", "forgotten"):
        action = {"taught":"teach", "replaced":"replace", "forgotten":"forget"}[kind]
        stages(reply, action, "missing" if kind == "taught" else "matched", kind)
    elif kind == "rolled_back":
        stages(reply, "rollback", admission=kind)
    else:
        stages(reply, {"ok":"status", "context_reset":"reset"}[kind])


def streams(rows):
    """Check each transition and every reopen independently within each stream."""
    check(len(rows) == 62, "Incomplete paired panel")
    for g in (0, 1):
        validate_operations([r for r in rows if r["group"] == g], sequence(g))


def validate_operations(stream, expected, check_chat_error=None):
    """Check the specified operations. Only the archival HOLD verifier expects a timeout."""
    state = undo = None
    facts = 0
    for r, (kind, label) in zip(stream, expected, strict=True):
        if kind == "open":
            check(r["kind"] == "open" and re.fullmatch("[0-9a-f]{64}", r["state"])
                  and state in (None, r["state"]), "Reload changed bytes")
            state = r["state"]
            continue
        check(r["before"] == state and re.fullmatch("[0-9a-f]{64}", r["after"]), "State continuity")
        reply = r["reply"]
        if kind in ("recall", "chat", "prose"):
            check(r["kind"] == kind and r.get("case", r.get("prompt")) == label and
                  r["after"] == state == r.get("mid", state), "Read mutated state or wrong order")
            if kind == "recall":
                check(r["mid"] == state, "Changed bank before comparator")
            elif kind == "chat" and check_chat_error is not None:
                check_chat_error(r)
            else:
                check(reply["status"] == "completion", "Missing ordinary completion")
                stages(reply, "complete", expression="untouched",
                       stopping="completion_limit_or_end", fallback="ordinary")
            continue
        check(r["kind"] == "op" and (r["line"], reply["status"]) == (label, kind), "Wrong operation")
        operation(reply, kind, label)
        if kind in ("taught", "replaced", "forgotten", "rolled_back"):
            check(state != r["after"], "Write did not commit")
            facts += (kind == "taught") - (kind == "forgotten")
            if kind == "replaced":
                undo = state
            if kind == "rolled_back":
                check(r["after"] == undo, "Rollback did not restore original bank")
        else:
            check(r["after"] == state, "Unexpected mutation")
        if kind in ("taught", "replaced", "forgotten", "rolled_back", "ok", "context_reset"):
            check((reply["facts"], reply["slots"]) == (facts, 2*facts), "Wrong occupancy")
        if kind == "ok":
            check(reply["capacity"] == 61 and reply["state_bytes"] == 515684 and
                  reply["quarantined"] == 0 and reply["disk_bytes"] == (1031449 if facts == 2 else 515765),
                  "State accounting")
        state = r["after"]


def ordinals(reply, target):
    """Offline only. A raw-vector head winner is diagnostic, never a gate or token chooser."""
    stages(reply, "query", "matched", "accepted", "solved", "native", "structural", "inactive")
    checks = []
    check(1 <= len(reply["tokens"]) <= 4, "Invalid emitted length")
    triples = zip(reply["ordinals"], reply["steps"], reply["tokens"], strict=True)
    for p, (row, step, token) in enumerate(triples):
        bank = row["bank_top"]
        check(all(type(x) is int and 0 <= x < 248320 for x in (token, bank))
              and type(row["position"]) is int and row["position"] == p
              and type(row["native_top"]) is int and row["native_top"] == token
              and row["agree"] is (bank == token) and type(row["stop"]) is bool
              and row["stop"] is step["stop"]
              and math.isfinite(row["norm"]) and row["norm"] > 0
              and math.isfinite(row["confidence"]) and row["confidence"] == step["confidence"] > 0,
              "Invalid ordinal receipt")
        y = target[p] if p < len(target) else None
        if y is None:
            category = "extra_token"
        elif token == y:
            category = "matched" if bank == y else "native_recovery"
        elif bank == y:
            category = "expression_miss"
        else:
            category = "shared_miss" if bank == token else "distinct_misses"
        checks.append(dict(position=p, target=y, bank_top=bank, native_top=token, category=category))
    return checks


def diagnostic_counts(rows, outcomes):
    labels = Counter(r["reply"]["diagnostics"]["parse"] for r in rows if "reply" in r)
    records = [o for case in outcomes for o in case["ordinals"]]
    return dict(parse=dict(labels), ordinals=len(records),
                bank_hits=sum(o["bank_top"] == o["target"] for o in records),
                native_hits=sum(o["native_top"] == o["target"] for o in records),
                disagreements=sum(o["bank_top"] != o["native_top"] for o in records),
                categories=dict(Counter(o["category"] for o in records)))


def recall(rows):
    marks = []
    for r in (x for x in rows if x["kind"] == "recall"):
        g, i = r["group"], CASES.index(r["case"])
        key, token, answer, target = PANEL[g][(0,1,2,1)[i]]
        live, prev = r["reply"], r["baseline"]
        check(r["line"] == form(key, (i+g)%2) and r["canonical"] == f"/query {key} color"
              and r["query"] == [6171, token, 2002, 1829, 869], "Question mismatch")
        check(live["status"] == prev["status"] == "answer" and live["active"] and prev["active"]
              and len(r["controls"]["untouched"]) == 4,
              "Missing active or unassisted response")
        check(len(r["donors"]) == len(live["tokens"]) and len(r["original"]) == len(prev["tokens"]),
              "Missing displacement receipts")
        exact = live["tokens"] == target and live["text"] == answer
        match = (prev["tokens"] == live["tokens"] and prev["steps"] == live["steps"]
                 and r["donors"] == r["original"] and prev["text"] == live["text"])
        stop = [s["stop"] for s in live["steps"]] == [False, True] and len(live["tokens"]) == 2
        marks.append(dict(group=g, case=r["case"], exact=exact, ordinals=ordinals(live, target),
                          previous=prev["tokens"] == target and prev["text"] == answer,
                          paired=match, stop=stop, untouched=r["controls"]["untouched"][:2] == target,
                          raw=r["controls"]["raw"] == target, B_gate=r["controls"]["B_gate"] == target))
    return marks


# Adapted from replay04 with the independent v0.5 prompt and donor schedule.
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
    check(resource["exit_code"] == 0 and resource["reason"] == "exit" and rows[-1]["kind"] == "closed"
          and 0 < resource["wall_seconds"] <= resource["limit_seconds"] == 600
          and 2_034_237_440 <= resource["peak_tree_rss_bytes"] <= resource["limit_bytes"] == 48*1024**3,
          "Incomplete worker or invalid resource measurements")
    check(rows[0]["comparator"] == BASE, "Wrong v0.4 comparator")
    check(0 < rows[-1]["wall_seconds"] <= resource["wall_seconds"] and
          0 < rows[-1]["cpu_seconds"] < math.inf, "Invalid worker timings")
    original_error = reference(rows)
    stream = rows[8:-1]
    streams(stream)
    outcomes = recall(stream)
    scores = distributions(folder, stream)
    check(len(outcomes) == 8 and len(scores) == 16, "Incomplete outcomes")
    prior = archive()
    check(prior["historical_decision"] == "HOLD" and prior["comparisons"] == 40,
          "Historical precision decision drift")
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
                diagnostics=diagnostic_counts(stream, outcomes),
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
