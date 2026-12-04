"""Historical translator regressions on synthetic, prevalidated input. No model access."""
import argparse
import json
from pathlib import Path
import tarfile
from unittest.mock import patch

if __package__:
    from . import bug2eval_cases as adapter
else:
    import bug2eval_cases as adapter

ARCHIVE = adapter.ROOT / "evidence/bug2eval09"
BASE = "eebf45229a1bc2a6fb429007d1b1d90556cd330a"
OLD = "endogen/scope08.py"
NEW = "endogen/context09.py"
SHA = "d6bc821d013c1e3f1ea3a33cc6c0c6212893a9a92da3a78414761559952a10f3"
KIND = "historical translator failure"
CASES = {
    "conditional_update": ("Update my favorite snack to cake if available.",
                           "/replace favorite snack cake if available", "clarify"),
    "uncertain_teach": ("Remember that my favorite snack is maybe cake.",
                        "/teach favorite snack maybe cake", "clarify"),
    "general_project": ("What is a project plan?", "clarify", "/chat What is a project plan?"),
}


def verifier(name):
    line, old, target = CASES[name]
    return f'''from importlib.util import find_spec
from endogen.scope08 import Clarify

if find_spec("endogen.context09") is None:
    from endogen.scope08 import translate
else:
    from endogen.context09 import translate


def classify(line):
    try:
        return translate(line, True)
    except Clarify:
        return "clarify"


# Exercise legitimate neighboring operations before the specific regression.
for line, expected in (
    ("Remember that my favorite snack is cake.", "/teach favorite snack cake"),
    ("Update my favorite snack to toast.", "/replace favorite snack toast"),
    ("What is my favorite snack?", "/query favorite snack"),
    ("What is its color?", "clarify"),
    ("/chat What is my favorite snack?", "/chat What is my favorite snack?"),
):
    if classify(line) != expected or translate(line, False) != line:
        raise RuntimeError("Neighboring behavior changed")
observed = classify({line!r})
if observed == {old!r}:
    raise AssertionError("{name} regression")
if observed != {target!r}:
    raise RuntimeError("Unexpected routing")
'''.encode()


def snapshots(name, archived=None):
    original = (adapter.git(adapter.ROOT, "show", BASE + ":" + OLD)
                if archived is None else archived[OLD])
    adapter.require(adapter.sha(original) == SHA and original == (adapter.ROOT/OLD).read_bytes(),
                    "v0.8 reference drift")
    shared = {"verify.py": verifier(name), "endogen/__init__.py": b"", OLD: original}
    return OLD, [shared, {**shared, NEW: (adapter.ROOT/NEW).read_bytes()}]


def unpack(path):
    allowed = {"verify.py", "endogen/__init__.py", OLD}
    if path.name == "workspace_after.tar.gz":
        allowed.add(NEW)
    with tarfile.open(path, "r:gz") as tar:
        members = tar.getmembers()
        adapter.require(len(members) == len(allowed) and {m.name for m in members} == allowed
                        and all(m.isfile() and m.size <= 65536 for m in members), "Unexpected snapshot")
        return {m.name: tar.extractfile(m).read() for m in members}


def metadata(dest, name, capture):
    data = json.loads((dest/"metadata.json").read_bytes())
    title = f"ENDOGEN {name} · {KIND}"
    source = dict(kind="directory_pair", before="before", after="after", changed_files=[NEW])
    prompt = dest/"prompt.md"
    if capture:
        # The shared adapter initially labels controls as injected. Preserve the actual lineage.
        data.update(title=title, source=source)
        prompt.write_bytes((title+"\n").encode())
        data["artifacts"]["prompt"].update(bytes=prompt.stat().st_size, sha256=adapter.sha(prompt.read_bytes()))
        adapter.write_json(dest/"metadata.json", data)
    adapter.require(data["source"] == source and data["title"] == title
                    and prompt.read_bytes() == (title+"\n").encode()
                    and data["expected"] == dict(before="fail", after="pass", verify_exit_code=0),
                    "Case provenance or verdict drift")


def check(root=ARCHIVE, *, capture=False, execute=False):
    adapter.require(not capture or execute, "Capture requires live verification")
    if capture:
        root.mkdir(parents=True, exist_ok=False)
    candidate = adapter.sha((adapter.ROOT/NEW).read_bytes())
    report = dict(bug2eval_commit=adapter.PIN, version="0.1.3", license="MIT", argv=adapter.ARGV,
                  parent=BASE, reference_sha256=SHA, candidate_sha256=candidate, cases={})
    with patch.object(adapter, "snapshots", snapshots), patch.object(adapter, "unpack", unpack):
        for name, (request, observed, expected) in CASES.items():
            dest = root/name
            if capture:
                adapter.capture(dest, name)
            metadata(dest, name, capture)
            row = adapter.validate(dest, name) if execute else adapter.inspect(dest, name)
            if not execute:
                row["validation"] = dict(before_exit=1, after_exit=0, failure=name+" regression",
                                         protected=True, timeouts=False)
            # The old module is identical on both sides. Record the selected entry point.
            row.pop("module")
            row["before"].update(module=OLD, module_sha256=SHA)
            row["after"].update(module=NEW, module_sha256=candidate)
            row.update(kind=KIND, request=request, observed=observed, expected=expected)
            report["cases"][name] = row
    receipt = root/"receipt.json"
    if capture:
        adapter.write_json(receipt, report)
    else:
        adapter.require(json.loads(receipt.read_bytes()) == report, "Receipt drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Trusted local Bug2Eval checkout at " + adapter.PIN)
    parser.add_argument("--capture", type=Path, help="New directory only. Requires Git history.")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    report = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case in report["cases"]:
        print(case, "verified v0.8 failure and v0.9 repair")
