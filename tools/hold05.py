"""Verify the interrupted v0.5 archive offline. Never qualifies a release."""
import argparse
import json
from pathlib import Path
from statistics import mean, median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import replay05 as full
from tools.lab03 import check
from tools.panel05 import sequence


def timeout(row):
    reply = row["reply"]
    check(reply["status"] == "error" and reply["reason"] == "Frozen decoder time budget exhausted"
          and row["untouched"] == [] and row["errors"] == [] and "tokens" not in reply,
          "Missing chat timeout or fabricated agreement")
    full.stages(reply, "complete", fallback="ordinary")


def observed(rows, resource):
    check(resource["exit_code"] == 1 and resource["reason"] == "exit"
          and 590 <= resource["wall_seconds"] <= resource["limit_seconds"] == 600
          and 0 < resource["peak_tree_rss_bytes"] <= resource["limit_bytes"] == 48 * 1024**3,
          "Unexpected termination receipt")
    check(rows[0]["comparator"] == full.BASE and len(rows) == 50, "Archive mismatch")
    error = full.reference(rows)
    stream = rows[8:]
    # Both streams were opened and taught before either was queried.
    check([r["group"] for r in stream] == [0]*4 + [1]*4 + [0]*27 + [1]*7,
          "Unexpected ordering in the partial trace")
    for g, n in enumerate((31, 11)):
        part = [r for r in stream if r["group"] == g]
        full.validate_operations(part, sequence(g)[:n], check_chat_error=timeout)
    answers = full.recall(stream)
    check(len(answers) == 4 and all(r["group"] == 0 for r in answers), "Unexpected recall panel")
    # Keep the failed chat as an error above. It generated no logits for scoring.
    scores = full.distributions(full.CURRENT, [r for r in stream if r["kind"] != "chat"])
    fields = ("before_nll", "after_nll", "excess", "kl_pq", "term", "changed_top")
    means = {}
    for arm, expected in (("automatic", 2), ("first", 2), ("second", 4)):
        items = [s for s in scores if s["arm"] == arm]
        check(len(items) == expected, "Unexpected donor count")
        means[arm] = {field: mean(x[field] for x in items) for field in fields}
    prior = full.archive()
    check(prior["historical_decision"] == "HOLD" and prior["comparisons"] == 40
          and prior["v04_precision_passed"], "Historical precision drift")
    check(all(s["passed"] and s["torch_error"] <= 1e-9 for s in scores), "Partial numerical drift")
    pairs = [r for r in stream if r["kind"] == "recall"]
    times = {key: [r[key]["seconds"] for r in pairs] for key in ("reply", "baseline")}
    return dict(release="HOLD", scientific="HOLD", historical="HOLD", eligible=False,
                reason="decoder timeout, incomplete panel", initialized=2, recall_contexts=1,
                prose_contexts=1, completed_chats=0, chat_errors=1, confidence_interval=None,
                worker_cpu_seconds=None, state_bytes=515684, resource=resource,
                observed_seconds=times, median_reply_seconds=median(times["reply"]),
                historical_head_max_error=error, historical_precision=prior,
                diagnostics=full.diagnostic_counts(stream, answers),
                abstentions=sum(r.get("reply", {}).get("status") == "abstain" for r in stream),
                totals={k: sum(a[k] for a in answers) for k in
                        ("exact", "previous", "paired", "stop", "untouched", "raw", "B_gate")},
                outcomes=answers, distributions=means, scores=scores,
                maxima={k: max(x[k] for x in scores) for k in full.ERRORS + ("torch_error",)})


def recount():
    folder = full.CURRENT
    try:
        full.recount(folder)
    except ValueError as exc:
        check(str(exc) == "Incomplete worker or invalid resource measurements", "Wrong full gate")
    else:
        raise ValueError("Incomplete worker accepted")
    rows = list(map(json.loads, (folder / "trace.jsonl").read_bytes().splitlines()))
    return observed(rows, json.loads((folder / "resource.json").read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true")
    parser.add_argument("--json", action="store_true", help="Compute without comparing to the saved report")
    args = parser.parse_args()
    if args.history:
        full.history()
    result = recount()
    if args.json:
        print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    else:
        saved = json.loads((full.CURRENT / "partial.json").read_bytes())
        check(full.comparable(json.loads(json.dumps(result)), saved), "Recount drift")
        for name, digest in json.loads((full.CURRENT / "sha256.json").read_bytes()).items():
            path = (ROOT / name).resolve()
            check(path.is_relative_to(ROOT) and full.sha(path.read_bytes()) == digest,
                  "Artifact drift " + name)
        print("Archive verified. RELEASING BLOCKED. Historical, functional and scientific HOLD.")
        print("One measured recall context.", result["totals"])
        for arm, row in result["distributions"].items():
            print(arm, "excess / KL", row["excess"], row["kl_pq"])
