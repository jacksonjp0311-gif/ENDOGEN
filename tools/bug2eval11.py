"""Historical routing and rollback regressions on synthetic, prevalidated input. No model access."""
import argparse
import json
from pathlib import Path
import tarfile
from unittest.mock import patch

if __package__:
    from . import bug2eval_cases as adapter
else:
    import bug2eval_cases as adapter

ARCHIVE = adapter.ROOT / "evidence/bug2eval11"
BASE = "2da308413fc3279f9e727a2757df69de6e3bcc83"
OLD = "endogen/intent10.py"
NEW = "endogen/intent11.py"
SHA = "e41dcc5fcb61afe674e81f4bb0baf770e82b512953d2d3d44e6b6a9eb8b20900"
CONTEXT = "endogen/context09.py"
CONTEXT_SHA = "381efcec2fa78426b1ccf1b26da4c4b93c598ee2808bbf260bd5324f33106b8c"
DEP = "endogen/scope08.py"
DEP_SHA = "d6bc821d013c1e3f1ea3a33cc6c0c6212893a9a92da3a78414761559952a10f3"
KIND = "historical translator failure"
ROLLBACK = "rollback_before_validation"
ENGINE = "endogen/engine.py"
DISK = "endogen/persistence.py"
PREVIOUS = {
    ENGINE: "6922bb1d1c39c8ea1061e693945c542b66b687c218f9daa51e9f3d8bcf942b3c",
    DISK: "762bdc04245b758c1ba5ab33507430ff49642f9baaa0b9e6c00bcd8497478350",
}
CASES = {
    ROLLBACK: ("/rollback", "invalid predecessor committed on error", "unchanged envelope on error"),
    "tentative_reckon": ("Update my favorite drink to milk I reckon.",
                         "/replace favorite drink milk I reckon", "clarify"),
    "likely_teach": ("Remember that my favorite drink is likely tea.",
                     "/teach favorite drink likely tea", "clarify"),
    "presumed_edit": ("Update my favorite snack to pie I presume.",
                      "/replace favorite snack pie I presume", "clarify"),
}


def rollback_verifier():
    # Keep the actual transaction, locking, comparison and serialization code.
    # Use a tiny deterministic schema in place of the Torch numerical decoder.
    return b'''import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Record

sys.modules["torch"] = Record(no_grad=lambda: lambda fn: fn)
sys.modules["endogen.bank"] = Record(CAPACITY=61)
sys.modules["endogen.address"] = Record(Core=None)
sys.modules["endogen.reader"] = Record(Reader=None, stop_signal=None)
sys.modules["endogen.relevance"] = Record(parse=None, MARKERS=None)
sys.modules["endogen.state"] = Record(Memory=None, STATE_BYTES=8)
from endogen.engine import Session
from endogen.persistence import DiskStore, NoRollbackError


class InvalidRecord(ValueError):
    pass


def decode(data):
    if not data.startswith(b"good"):
        raise InvalidRecord()
    return Record(dumps=lambda: data, bank=Record(facts=0, n=0))


with TemporaryDirectory() as root:
    session = Session.__new__(Session)
    session._decode = decode
    disk = session.disk = DiskStore(root, "demo", "fixture", 8)
    cmd = Record(action="rollback")
    good, other, invalid = b"good-old", b"good-new", bytes(8)
    disk.save(good, None)
    disk.save(other, good)
    if session._run(cmd, None)["status"] != "rolled_back" or disk.load() != good:
        raise RuntimeError("Valid undo failed")
    try:
        session._run(cmd, None)
    except NoRollbackError:
        pass
    else:
        raise RuntimeError("Undo was reusable")
    disk.save(invalid, good)
    disk.save(other, invalid)
    image = disk.path.read_bytes()
    try:
        session._run(cmd, None)
    except InvalidRecord:
        pass
    else:
        raise RuntimeError("Invalid predecessor accepted")
    if disk.load() == invalid:
        raise AssertionError("rollback_before_validation regression")
    if disk.path.read_bytes() != image or disk.load() != other:
        raise RuntimeError("Expected exact preservation of both copies")
'''


def verifier(name):
    if name == ROLLBACK:
        return rollback_verifier()
    line, old, target = CASES[name]
    return f'''from importlib.util import find_spec
from endogen.scope08 import Clarify

if find_spec("endogen.intent11") is None:
    from endogen.intent10 import route
else:
    from endogen.intent11 import route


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
    ("/teach favorite drink likely tea", "/teach favorite drink likely tea"),
    ("/chat Update my favorite snack to pie I presume.", "/chat Update my favorite snack to pie I presume."),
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
    if name == ROLLBACK:
        before, after = shared.copy(), shared.copy()
        for module, digest in PREVIOUS.items():
            before[module] = (adapter.git(adapter.ROOT, "show", BASE + ":" + module)
                              if archived is None else archived[module])
            adapter.require(adapter.sha(before[module]) == digest, "Rollback reference drift")
            after[module] = (adapter.ROOT/module).read_bytes()
        return ENGINE, [before, after]
    for module, digest in ((OLD, SHA), (CONTEXT, CONTEXT_SHA), (DEP, DEP_SHA)):
        source = (adapter.git(adapter.ROOT, "show", BASE + ":" + module)
                  if archived is None else archived[module])
        adapter.require(adapter.sha(source) == digest and source == (adapter.ROOT/module).read_bytes(),
                        "v0.10 reference drift")
        shared[module] = source
    return OLD, [shared, {**shared, NEW: (adapter.ROOT/NEW).read_bytes()}]


def unpack(path):
    allowed = {"verify.py", "endogen/__init__.py", OLD, CONTEXT, DEP}
    if path.parent.parent.name == ROLLBACK:
        allowed = {"verify.py", "endogen/__init__.py", ENGINE, DISK}
    elif path.name == "workspace_after.tar.gz":
        allowed.add(NEW)
    with tarfile.open(path, "r:gz") as tar:
        members = tar.getmembers()
        adapter.require(len(members) == len(allowed) and {m.name for m in members} == allowed
                        and all(m.isfile() and m.size <= 65536 for m in members), "Unexpected snapshot")
        return {m.name: tar.extractfile(m).read() for m in members}


def kind(name):
    return "historical rollback failure" if name == ROLLBACK else KIND


def metadata(dest, name, capture):
    data = json.loads((dest/"metadata.json").read_bytes())
    title = f"ENDOGEN {name} · {kind(name)}"
    source = dict(kind="directory_pair", before="before", after="after", changed_files=list(PREVIOUS) if name == ROLLBACK else [NEW])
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
                  shared_sha256={DEP: DEP_SHA, CONTEXT: CONTEXT_SHA}, cases={})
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
            # Record the selected entry point and each changed dependency.
            row.pop("module")
            if name == ROLLBACK:
                for part in ("before", "after"):
                    source = unpack(dest / f"artifacts/workspace_{part}.tar.gz")
                    row[part].update(module=ENGINE, persistence_sha256=adapter.sha(source[DISK]))
            else:
                row["before"].update(module=OLD, module_sha256=SHA)
                row["after"].update(module=NEW, module_sha256=candidate)
            row.update(kind=kind(name), request=request, observed=observed, expected=expected)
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
        print(case, "verified v0.10 failure and v0.11 repair")
