"""Historical v0.6 question-boundary reductions. No model or memory operations."""
import argparse
import ast
import json
from pathlib import Path
import tarfile
from unittest.mock import patch

if __package__:
    from . import bug2eval_cases as adapter
else:
    import bug2eval_cases as adapter

ARCHIVE = adapter.ROOT / "evidence/bug2eval07"
BASE = "3a40e61c663a7c4a624aa5cd594e4969bda869d5"
CLI = "endogen/cli.py"
NEW = "endogen/requests07.py"
CLI_HASH = "076a1e9f8b6cf91760322b7b9d78f9ac724ecf9ed23b92d0ae92147a02068708"
EXCERPT_HASH = "093fbf502f8e876b026ad34e4f8bcccb2c9e9c7c5ae9f95c5983b4e8412a2c72"
DEPS = {
    "endogen/ask.py": "9a7434ac12ff82df1c5cf49790f88acbe44e78cd39b23e8f859e521c49815e4f",
    "endogen/dialog.py": "c6456168c842354368615b5b2bc4c1b82659bd35cb3962ecf162b79edc9ec169",
    "endogen/line.py": "7e1b56bc0b0d1e4c385a48d0fd3b56e957609670529b447f91a081377b606257",
}
KIND = "historical reduced reproduction"
CASES = {
    "comma_choices": ("/ask What color is bird, lake?", "unsupported", "ambiguous"),
    "double_question": ("/ask What color is bird??", "ambiguous", "unsupported"),
    "ask_spaces": ("/ask   What  color is bird?", "unsupported", "/query bird color"),
}


def verifier(name):
    line, old, target = CASES[name]
    return f'''from endogen.cli import _canonical
from endogen.dialog import AmbiguousQuestion


def classify(line):
    try:
        return _canonical(line)
    except AmbiguousQuestion:
        return "ambiguous"
    except ValueError:
        return "unsupported"


# Nearby valid, ambiguous, hidden-separator and unmarked inputs must stay distinct.
for request, expected in (
    ("/ask What color is bird?", "/query bird color"),
    ("/ask What color is bird or lake?", "ambiguous"),
    ("/ask What\\tcolor is bird?", "unsupported"),
    ("What color is bird?", "What color is bird?"),
):
    if classify(request) != expected:
        raise RuntimeError("Neighboring parser behavior changed")
observed = classify({line!r})
if observed == {old!r}:
    raise AssertionError("{name} regression")
if observed != {target!r}:
    raise RuntimeError("Unexpected response")
'''.encode()


def excerpt(raw):
    """Extract the parser and its own import/usage lines without importing the model."""
    source = raw.decode("utf8")
    selected = []
    for node in ast.parse(source).body:
        if ((isinstance(node, ast.ImportFrom) and node.module in ("ask", "line", "dialog", "requests07"))
                or (isinstance(node, ast.Import) and node.names[0].name == "re")
                or (isinstance(node, ast.Assign) and node.targets[0].id == "QUESTIONS")
                or (isinstance(node, ast.FunctionDef) and node.name == "_canonical")):
            selected.append(ast.get_source_segment(source, node))
    return ("\n".join(selected) + "\n").encode()


def snapshots(name, archived=None):
    shared = {"verify.py": verifier(name), "endogen/__init__.py": b""}
    for path, digest in DEPS.items():
        data = (adapter.ROOT/path).read_bytes()
        adapter.require(adapter.sha(data) == digest, "Parser dependency drift")
        if archived is None:
            adapter.require(data == adapter.git(adapter.ROOT, "show", BASE + ":" + path), "Wrong dependency")
        shared[path] = data
    if archived is None:
        old = adapter.git(adapter.ROOT, "show", BASE + ":" + CLI)
        adapter.require(adapter.sha(old) == CLI_HASH, "Wrong historical console")
        before = excerpt(old)
    else:
        before = archived[CLI]
    adapter.require(adapter.sha(before) == EXCERPT_HASH, "Historical parser excerpt changed")
    after = excerpt((adapter.ROOT/CLI).read_bytes())
    return CLI, [{**shared, CLI: before}, {**shared, CLI: after, NEW: (adapter.ROOT/NEW).read_bytes()}]


def unpack(path):
    """Read only the allowlisted plain Python files. No archive extraction here."""
    allowed = {"verify.py", "endogen/__init__.py", CLI, *DEPS}
    if path.name == "workspace_after.tar.gz":
        allowed.add(NEW)
    with tarfile.open(path, "r:gz") as tar:
        items = tar.getmembers()
        adapter.require(len(items) == len(allowed) and {m.name for m in items} == allowed
                        and all(m.isfile() and m.size <= 65536 for m in items), "Unexpected snapshot")
        return {m.name: tar.extractfile(m).read() for m in items}


def metadata(dest, name, capture):
    data = json.loads((dest/"metadata.json").read_bytes())
    title = f"ENDOGEN {name} · {KIND}"
    source = dict(kind="directory_pair", before="before", after="after", changed_files=[CLI, NEW])
    prompt = dest/"prompt.md"
    if capture:
        # Replace the inherited mutation label and account for the added parser module.
        data.update(title=title, source=source)
        prompt.write_bytes((title+"\n").encode())
        data["artifacts"]["prompt"].update(bytes=prompt.stat().st_size, sha256=adapter.sha(prompt.read_bytes()))
        adapter.write_json(dest/"metadata.json", data)
    adapter.require(data["source"] == source and data["title"] == title
                    and prompt.read_bytes() == (title+"\n").encode()
                    and data["expected"] == dict(before="fail", after="pass", verify_exit_code=0),
                    "Case provenance or verdict drift")


def check(root=ARCHIVE, *, capture=False, execute=False):
    adapter.require(not capture or execute, "Capture requires a live verifier")
    if capture:
        root.mkdir(parents=True, exist_ok=False)
    report = dict(bug2eval_commit=adapter.PIN, version="0.1.3", license="MIT", argv=adapter.ARGV,
                  parent=BASE, parent_cli_sha256=CLI_HASH, shared_sha256=DEPS,
                  candidate_cli_sha256=adapter.sha((adapter.ROOT/CLI).read_bytes()),
                  candidate_parser_sha256=adapter.sha((adapter.ROOT/NEW).read_bytes()), cases={})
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
    parser.add_argument("checkout", type=Path, help="Trusted Bug2Eval checkout at " + adapter.PIN)
    parser.add_argument("--capture", type=Path, help="Nonexistent output directory. Requires Git history.")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    report = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case in report["cases"]:
        print(case, "verified historical failure and repaired reference")
