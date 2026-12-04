"""Optional offline v0.6 controls. No live model, inference, or campaign resumption."""
import argparse
import ast
import json
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import bug2eval03 as harness
else:
    import bug2eval03 as harness

adapter = harness.adapter
ARCHIVE = adapter.ROOT / "evidence/bug2eval06"
PRIOR = "5d6f725317eb0fef76973a7aa6d4e6755c784d2ca7844a00be8f59e5567682f1"
SCORED = [(0, "initial"), (0, "other"), (0, "latest"), (0, "retained")]
CASES = {
    "partial_panel": (
        "closed is not True or actual != planned", "actual != planned[:len(actual)]",
        """from endogen.ledger06 import require_complete
scored = """ + repr(SCORED) + """
planned = scored + [(1, case) for _, case in scored]
require_complete(planned, planned, True)
for rows, closed in ((scored, False), (scored, True), (planned, False),
                     (planned[::-1], True), (planned + scored, True)):
    try:
        require_complete(planned, rows, closed)
    except ValueError:
        continue
    raise AssertionError("partial_panel regression")
"""),
    "repeat_score": (
        "seen.intersection(_unique(proposed))", "seen.issuperset(_unique(proposed))",
        """from endogen.ledger06 import reject_replay
scored = """ + repr(SCORED) + """
new = [(1, "initial")]
reject_replay(scored, new)
for proposal in (new + scored[-1:], scored, new + new):
    try:
        reject_replay(scored, proposal)
    except ValueError:
        continue
    raise AssertionError("repeat_score regression")
"""),
    "chat_turn": (
        "248046, 198,", "198,",
        """from endogen.chat import frame
for content in ([1, 2, 3], [7], [5] * 52):
    result = frame(content.copy())
    expected = [248045, 846, 198] + content + [248046, 198, 248045, 74455, 198, 248068, 271, 248069, 271]
    if result != expected:
        raise AssertionError("chat_turn regression")
for invalid in ([], [5] * 53, [248046], [-1], [True]):
    try:
        frame(invalid)
    except ValueError:
        continue
    raise AssertionError("chat_turn regression")
"""),
}


def observed():
    """Keep the historical interruption separate from the injected faults."""
    raw = (adapter.ROOT / "evidence/v0.5.0/partial.json").read_bytes()
    adapter.require(adapter.sha(raw) == PRIOR, "Unexpected historical receipt")
    report = json.loads(raw)
    ids = [(row["group"], row["case"]) for row in report["outcomes"]]
    adapter.require(report["release"] == "HOLD" and report["eligible"] is False
                    and ids == SCORED, "Prior outcome drift")
    return ids


def snapshots(name, archived=None):
    adapter.require(name in CASES, "Unknown case")
    original, mutant, verifier = CASES[name]
    if name == "chat_turn":
        module = "endogen/chat.py"
        source = (adapter.ROOT / module).read_text(encoding="utf8")
        fn, = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "frame"]
        after = ast.get_source_segment(source, fn) + "\n"
    else:
        # The disposable package needs no application imports.
        module = "endogen/ledger06.py"
        after = (adapter.ROOT / "tools/ledger06.py").read_text(encoding="utf8")
    adapter.require(after.count(original) == 1, "Mutation site drift")
    before = after.replace(original, mutant, 1)
    shared = {"verify.py": verifier.encode(), "endogen/__init__.py": b""}
    return module, [dict(shared, **{module: source.encode()}) for source in (before, after)]


def check(root=ARCHIVE, *, capture=False, execute=False):
    observed()
    with patch.object(adapter, "snapshots", snapshots), patch.object(harness, "CONTROLS", CASES):
        report = harness.check(root, capture=capture, execute=execute)
    for name, case in report["cases"].items():
        meta = json.loads((root / name / "metadata.json").read_bytes())
        title = f"ENDOGEN {name} · injected functional control"
        adapter.require(meta["title"] == title and (root/name/"prompt.md").read_bytes() == (title+"\n").encode()
                        and meta["source"] == dict(kind="directory_pair", before="before", after="after",
                                                   changed_files=[case["module"]])
                        and meta["expected"] == dict(before="fail", after="pass", verify_exit_code=0),
                        "Fixture provenance or verdict drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Clean Bug2Eval checkout at " + adapter.PIN)
    parser.add_argument("--capture", type=Path, help="New directory for the three offline pairs")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    report = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case in report["cases"]:
        print(case, "controlled mutation rejected, reference passed")
