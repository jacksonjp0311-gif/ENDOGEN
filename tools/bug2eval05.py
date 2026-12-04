"""Offline v0.5 Bug2Eval pairs. Two historical reductions and three injected controls."""
import argparse
import ast
import json
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import bug2eval_cases as adapter
else:
    import bug2eval_cases as adapter

ARCHIVE = adapter.ROOT / "evidence/bug2eval05"
BASE = "9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf"
BEFORE = "f36492597c97693b6d7a9f59b9e23de4e9f1a155"
AFTER = "a8c1d1ea5627415a0f42dbddd65c77331f460e1b"
PRELOAD = "tools/smoke04.py"
PARSER = "endogen/relevance.py"
HISTORICAL = {
    "preload_digest": """from hashlib import sha256
from types import SimpleNamespace
from endogen import excerpt

excerpt.GATE_HASH = sha256(b"known").hexdigest()
def run(data):
    excerpt.execute(SimpleNamespace(gate=SimpleNamespace(read_bytes=lambda: data)))

try:
    run(b"known")
except NameError as error:
    if error.name != "hashlib":
        raise
    raise AssertionError("preload_digest regression") from error
try:
    run(b"other")
except ValueError as error:
    if "B_gate checkpoint" not in str(error):
        raise
else:
    raise AssertionError("preload_digest regression")
""",
    "write_separator": r"""from endogen.excerpt import parse

class TinyText:
    def encode(self, s):
        return [{" bird": 101, " color": 102, " red": 103}[s]]

text = TinyText()
valid = parse("/teach bird color red", text)
if valid.action != "teach" or parse("/teach bird color red\r\n", text) != valid:
    raise AssertionError("write_separator regression")
accepted = []
for sep in ("\t", "\n", "\u00a0"):
    try:
        result = parse("/teach bird" + sep + "color red", text)
    except ValueError:
        continue
    if result != valid:
        raise RuntimeError("Unexpected parse")
    accepted.append(sep)
if accepted:
    raise AssertionError("write_separator regression")
""",
}
CONTROLS = {
    "correct_authority": (
        "dialog.py", 'return "/replace " + rest', 'return "/teach " + rest',
        """from endogen.dialog import translate
for fields in ("oak color red!", "map size small small"):
    if translate("/correct " + fields) != "/replace " + fields:
        raise AssertionError("correct_authority regression")
"""),
    "ambiguous_read": (
        "dialog.py", 'raise AmbiguousQuestion("Ask about one key and one relation at a time.")',
        'rest = rest.partition("?")[0] + "?"',
        """from endogen.dialog import AmbiguousQuestion, translate
question = "/ask What color is birch?"
if translate(question) != "/query birch color":
    raise AssertionError("ambiguous_read regression")
try:
    translate(question + " What color is cedar?")
except AmbiguousQuestion:
    pass
else:
    raise AssertionError("ambiguous_read regression")
"""),
    "unmarked_input": (
        "dialog.py", '        return line', '        rest = line',
        """from endogen.dialog import translate
for plain in ("What color is birch?", "What is cedar's size?", "correct oak color red!"):
    if translate(plain) != plain:
        raise AssertionError("unmarked_input regression")
"""),
}


def excerpt(source, names):
    """Keep the actual definition lines, including any class decorators."""
    lines = source.splitlines(keepends=True)
    nodes = {n.name: n for n in ast.parse(source).body if isinstance(n, (ast.ClassDef, ast.FunctionDef))}
    out = []
    for name in names:
        node = nodes[name]
        first = (node.decorator_list or [node])[0].lineno
        out.extend(lines[first - 1:node.end_lineno])
        out.append("\n")
    return "".join(out)


def parser_source(original, validator=""):
    state = (adapter.ROOT / "endogen/state.py").read_text(encoding="utf8")
    grammar = excerpt(state, ["_patterns", "_reserved", "_matches", "locate"])
    markers = json.loads((adapter.ROOT / "endogen/markers.json").read_bytes())
    return ("from dataclasses import dataclass\nimport re\n\nMAX_LENGTH = 4\n"
            + f"MARKERS = {markers!r}\n\n" + grammar + validator
            + excerpt(original, ["Command", "parse"])).encode()


def guard(source):
    lines = source.splitlines(keepends=True)
    nodes = ast.parse(source).body
    imp, = [x for x in nodes if isinstance(x, ast.ImportFrom) and x.module == "hashlib"]
    fn, = [x for x in nodes if isinstance(x, ast.FunctionDef) and x.name == "execute"]
    test = next(x for x in fn.body if isinstance(x, ast.If))
    return (lines[imp.lineno - 1] + "\n" + lines[fn.lineno - 1] +
            "".join(lines[test.lineno - 1:test.end_lineno])).encode()


def history(name, capture):
    """A full clone authenticates extraction. Replay also works in a source archive."""
    if name == "preload_digest":
        after = (adapter.ROOT / PRELOAD).read_bytes()
        original = guard(after.decode()).replace(b"if sha256(", b"if hashlib.sha256(")
        fixed = guard(after.decode())
        adapter.require(adapter.sha(original) ==
                        "7cb321fec0f5833a275dbc4efcea218056d316601706014c8cf27b125e8ed5be",
                        "Historical digest excerpt drift")
        adapter.require(adapter.sha(fixed) ==
                        "d6e31315069d01503113732a7ddafe2f743480d857e63d24c797656d99505934",
                        "Corrected digest excerpt drift")
        if capture:
            adapter.require(original == guard(adapter.git(adapter.ROOT, "show", BEFORE+":"+PRELOAD).decode())
                            and after == adapter.git(adapter.ROOT, "show", AFTER+":"+PRELOAD),
                            "Digest change does not match Git")
    else:
        after = (adapter.ROOT / PARSER).read_bytes()
        old = after.replace(b"from .line import validate\n", b"").replace(
            b"validate(line).strip()", b"line.strip()")
        adapter.require(adapter.sha(old) ==
                        "1d6d86ed1d5b984b1db314b5fc32e1ef6cbc70958887a16fa7da159ed7e8a36c",
                        "Historical parser drift")
        if capture:
            adapter.require(old == adapter.git(adapter.ROOT, "show", BASE+":"+PARSER),
                            "Parser does not match Git")
            for path in ("endogen/state.py", "endogen/markers.json", "endogen/bank.py"):
                adapter.require((adapter.ROOT/path).read_bytes() == adapter.git(adapter.ROOT, "show", BASE+":"+path),
                                "Historical dependency changed")
        validator = (adapter.ROOT / "endogen/line.py").read_text(encoding="utf8")
        original = parser_source(old.decode())
        fixed = parser_source(after.decode(), excerpt(validator, ["validate"]))
    return original, fixed


def check(root=ARCHIVE, *, capture=False, execute=False):
    adapter.require(not capture or execute, "Capture requires a live verifier")
    if capture:
        root.mkdir(parents=True, exist_ok=False)
    original_snapshots = adapter.snapshots

    def snapshots(name, archived=None):
        if name not in HISTORICAL:
            return original_snapshots(name, archived)
        path = "endogen/excerpt.py"
        shared = {"verify.py": HISTORICAL[name].encode(), "endogen/__init__.py": b""}
        return path, [dict(shared, **{path: content}) for content in history(name, capture)]

    report = dict(bug2eval_commit=adapter.PIN, version="0.1.3", license="MIT", argv=adapter.ARGV, cases={})
    with patch.dict(adapter.CONTROLS, CONTROLS), patch.object(adapter, "snapshots", snapshots):
        for name in (*HISTORICAL, *CONTROLS):
            case = root / name
            if capture:
                adapter.capture(case, name)
            if name in HISTORICAL:
                # The old adapter's generic label describes injected cases only.
                title = f"ENDOGEN {name} · historical reduced reproduction"
                meta = json.loads((case/"metadata.json").read_bytes())
                prompt = case/"prompt.md"
                if capture:
                    meta["title"] = title
                    prompt.write_bytes((title+"\n").encode())
                    meta["artifacts"]["prompt"].update(bytes=prompt.stat().st_size,
                                                       sha256=adapter.sha(prompt.read_bytes()))
                    adapter.write_json(case/"metadata.json", meta)
                adapter.require(meta["title"] == title and prompt.read_bytes() == (title+"\n").encode(),
                                "Historical case mislabeled")
            data = adapter.validate(case, name) if execute else adapter.inspect(case, name)
            if name in HISTORICAL:
                data["kind"] = "historical reduced reproduction"
            if not execute:
                data["validation"] = dict(before_exit=1, after_exit=0, failure=name+" regression",
                                          protected=True, timeouts=False)
            report["cases"][name] = data
    receipt = root/"receipt.json"
    if capture:
        adapter.write_json(receipt, report)
    else:
        adapter.require(json.loads(receipt.read_bytes()) == report, "Validation receipt mismatch")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Clean Bug2Eval checkout at " + adapter.PIN)
    parser.add_argument("--capture", type=Path, help="New directory for five cases")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    report = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case, outcome in report["cases"].items():
        print(case, outcome["kind"], "expected assertion detected, reference passed")
