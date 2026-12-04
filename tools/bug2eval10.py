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

ARCHIVE = adapter.ROOT / "evidence/bug2eval10"
BASE = "6b5b276b3ce0f69178b6957e540f62fc0633d3aa"
OLD = "endogen/context09.py"
NEW = "endogen/intent10.py"
SHA = "381efcec2fa78426b1ccf1b26da4c4b93c598ee2808bbf260bd5324f33106b8c"
DEP = "endogen/scope08.py"
DEP_SHA = "d6bc821d013c1e3f1ea3a33cc6c0c6212893a9a92da3a78414761559952a10f3"
KIND = "historical translator failure"
CASES = {
    "hedged_edit": ("Update my favorite snack to cake I think.",
                    "/replace favorite snack cake I think", "clarify"),
    "tentative_teach": ("Remember that my favorite snack is apparently cake.",
                        "/teach favorite snack apparently cake", "clarify"),
    "ambiguous_delete": ("Forget the venue of project someone.", "/forget someone venue", "clarify"),
}


def verifier(name):
    line, old, target = CASES[name]
    return f'''from importlib.util import find_spec
from endogen.scope08 import Clarify

if find_spec("endogen.intent10") is None:
    from endogen.context09 import route
else:
    from endogen.intent10 import route


def classify(line):
    try:
        return route(line, True)[0]
    except Clarify:
        return "clarify"


# Exercise legitimate neighboring operations before the specific regression.
for line, expected in (
    ("Remember that my favorite snack is cake.", "/teach favorite snack cake"),
    ("Update my favorite snack to toast.", "/replace favorite snack toast"),
    ("Forget the venue of project sky.", "/forget sky venue"),
    ("What is my favorite snack?", "/query favorite snack"),
    ("What is its color?", "clarify"),
    ("/chat What is my favorite snack?", "/chat What is my favorite snack?"),
):
    if classify(line) != expected or route(line, False) != (line, None):
        raise RuntimeError("Neighboring behavior changed")
if route({line!r}, False) != ({line!r}, None):
    raise RuntimeError("Opt-out changed")
observed = classify({line!r})
if observed == {old!r}:
    raise AssertionError("{name} regression")
if observed != {target!r}:
    raise RuntimeError("Unexpected routing")
'''.encode()


def snapshots(name, archived=None):
    shared = {"verify.py": verifier(name), "endogen/__init__.py": b""}
    for module, digest in ((OLD, SHA), (DEP, DEP_SHA)):
        source = (adapter.git(adapter.ROOT, "show", BASE + ":" + module)
                  if archived is None else archived[module])
        adapter.require(adapter.sha(source) == digest and source == (adapter.ROOT/module).read_bytes(),
                        "v0.9 reference drift")
        shared[module] = source
    return OLD, [shared, {**shared, NEW: (adapter.ROOT/NEW).read_bytes()}]


def unpack(path):
    allowed = {"verify.py", "endogen/__init__.py", OLD, DEP}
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
                  parent=BASE, reference_sha256=SHA, candidate_sha256=candidate,
                  shared_sha256={DEP: DEP_SHA}, cases={})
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
        print(case, "verified v0.9 failure and v0.10 repair")
