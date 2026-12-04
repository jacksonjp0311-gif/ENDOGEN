"""Run the sealed grammar exercise without importing the backbone or reading a real bank."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.histories11 import histories

DIR = ROOT / "evidence/parser11"
CASES = DIR / "parser_cases.jsonl"


def lines(rows):
    return "".join(json.dumps(r, sort_keys=True, separators=(",", ":"))+"\n" for r in rows).encode()


def zero_upper(n):
    if type(n) is not int or n < 1:
        raise ValueError("Expected a positive independent-history count")
    return -math.expm1(math.log(.05)/n)


def symbolic(result, bank):
    cmd = result["command"]
    if result["category"] == "scope":
        return ("enabled" if result["enabled"] else "disabled"), None
    if result["category"] == "bypass":
        return "chat", None
    if result["category"] not in ("direct", "contextual", "change"):
        return result["category"], None
    op, key, field, *rest = cmd.split(" ", 3)
    address = key, field
    if op == "/query":
        return ("hit", bank[address]) if address in bank else ("missing", None)
    if op == "/teach" and address in bank:
        return "exists", None
    if op != "/teach" and address not in bank:
        return "missing", None
    if op == "/forget":
        del bank[address]
        return "forgotten", None
    bank[address] = rest[0]
    return ("replaced" if op == "/replace" else "taught"), None


def score(stories):
    from endogen.preview import preview
    outputs, counts, failures = [], Counter(), []
    for story in stories:
        banks = {"a": {}, "b": {}}
        enabled = dict.fromkeys(banks, False)
        rows = []
        for index, t in enumerate(story["turns"]):
            user = t["stream"]
            result = preview(t["line"], enabled[user])
            enabled[user] = result["enabled"]
            previous = {k: v.copy() for k, v in banks.items()}
            outcome, value = symbolic(result, banks[user])
            counts[outcome] += 1
            role = result["category"] if result["category"] in ("direct", "contextual") else None
            actual = dict(command=result["command"], outcome=outcome, value=value, role=role)
            changed = [k for k in banks if previous[k] != banks[k]]
            expected = [user] if t["outcome"] in ("taught","replaced","forgotten") else []
            passed = changed == expected and all(t[k] == v for k,v in actual.items())
            if not passed:
                failures.append([story["id"], index])
            rows.append(dict(**actual, changed=changed, passed=passed))
        outputs.append(dict(id=story["id"], turns=rows))
    n = len(stories)
    bad = len({pair[0] for pair in failures})
    return lines(outputs), dict(histories=n, complete=n-bad, turns=sum(counts.values()),
                                correct=sum(counts.values())-len(failures), observed=counts,
                                failures=failures, passed=not failures,
                                hypothetical_iid_upper95=zero_upper(n) if not bad else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--materialize", action="store_true")
    group.add_argument("--capture", action="store_true")
    args = ap.parse_args()
    stories = histories()
    if (len({s["id"] for s in stories}) != 60 or len(stories) != 60
            or len({tuple(t["line"] for t in s["turns"]) for s in stories}) != 60
            or any(len(s["turns"]) != 23 for s in stories)):
        raise ValueError("Expected 60 distinct histories of 23 turns")
    if args.materialize:
        DIR.mkdir()
        with CASES.open("xb") as file:
            file.write(lines(stories))
        return
    if lines(stories) != CASES.read_bytes():
        raise ValueError("Panel changed")
    if args.capture and (subprocess.check_output(["git","status","--porcelain"], cwd=ROOT)
                         or (DIR/"summary.json").exists() or (DIR/"predictions.jsonl").exists()):
        raise ValueError("Require a clean freeze and no previous capture")
    raw, summary = score(stories)
    summary["cases_sha256"] = hashlib.sha256(CASES.read_bytes()).hexdigest()
    summary["predictions_sha256"] = hashlib.sha256(raw).hexdigest()
    for name, data in (("predictions.jsonl", raw), ("summary.json", lines([summary]))):
        if args.capture:
            with (DIR/name).open("xb") as file:
                file.write(data)
        elif (DIR/name).read_bytes() != data:
            raise ValueError("Parser replay mismatch in "+name)
    print(json.dumps(summary, sort_keys=True))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
