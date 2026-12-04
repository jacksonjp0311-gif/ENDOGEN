"""Post-run control for chat evidence. Does not alter the frozen scorer or run a model."""
import argparse
import ast
import json
import math
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import bug2eval03 as harness
else:
    import bug2eval03 as harness

ARCHIVE = harness.adapter.ROOT / "evidence/timeout05"
NAME = "timeout_parity"
# Deliberately exclude prompt content, timings and state hashes.
OBSERVED = {"reply": {"status": "error", "reason": "Frozen decoder time budget exhausted"},
            "untouched": [], "errors": []}


def classify(row):
    """Require a completed, inactive, two-step response and two measured comparisons."""
    reply = row["reply"]
    emitted = reply.get("tokens", [])
    baseline = row["untouched"]
    errors = row["errors"]
    if (reply.get("status") != "completion" or
            len(emitted) != 2 or len(baseline) != 2 or len(errors) != 2):
        return "incomplete"
    if reply.get("active") is not False or emitted != baseline:
        return "mismatch"
    if not all(math.isfinite(x) and 0 <= x <= .001 for x in errors):
        return "mismatch"
    return "matched"


def observed():
    """Bind the reduced failure to the unmodified archived diagnostic fields."""
    data = (harness.adapter.ROOT / "evidence/v0.5.0/trace.jsonl").read_bytes()
    rows = [row for row in map(json.loads, data.splitlines()) if row["kind"] == "chat"
            and row["reply"]["status"] == "error" and row["group"] == 0]
    harness.adapter.require(len(rows) == 1, "Expected one recorded group-0 chat failure")
    row = rows[0]
    reply = row["reply"]
    reduced = dict(reply={k: reply[k] for k in ("status", "reason")},
                   untouched=row["untouched"], errors=row["errors"])
    harness.adapter.require(reduced == OBSERVED and not reply.get("tokens")
                            and reply["diagnostics"]["expression"] == "skipped"
                            and reply["diagnostics"]["stopping"] == "skipped",
                            "Recorded failure changed")
    return reduced


VERIFY = """from endogen.chat_receipt import classify

def row(tokens, errors):
    return dict(reply=dict(status="completion", active=False, tokens=tokens),
                untouched=tokens.copy(), errors=errors)

observed = """ + repr(OBSERVED) + """
actual = [classify(x) for x in (observed, row([], []), row([6], [0.]),
                                row([6, 8], [0., 0.]), row([6, 8], [0., .1]))]
if actual != ["incomplete", "incomplete", "incomplete", "matched", "mismatch"]:
    raise AssertionError("timeout_parity regression")
"""


def snapshots(name, archived=None):
    harness.adapter.require(name == NAME, "Unknown case")
    src = Path(__file__).read_text(encoding="utf8")
    fn, = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "classify"]
    after = "import math\n\n" + ast.get_source_segment(src, fn) + "\n"
    target = 'return "incomplete"'
    harness.adapter.require(after.count(target) == 1, "Mutation site drift")
    before = after.replace(target, 'return "matched" if emitted == baseline else "incomplete"')
    module = "endogen/chat_receipt.py"
    shared = {"endogen/__init__.py": b"", "verify.py": VERIFY.encode()}
    return module, [dict(shared, **{module: source.encode()}) for source in (before, after)]


def check(root=ARCHIVE, *, capture=False, execute=False):
    observed()
    with patch.object(harness.adapter, "snapshots", snapshots), patch.object(harness, "CONTROLS", {NAME: None}):
        return harness.check(root, capture=capture, execute=execute)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout", type=Path, help="Clean Bug2Eval checkout at " + harness.adapter.PIN)
    p.add_argument("--capture", type=Path, help="New destination for the auxiliary control")
    args = p.parse_args()
    harness.adapter.setup(args.checkout)
    check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    print(NAME, "controlled mutation rejected, reference passed | recorded chat remains incomplete")
