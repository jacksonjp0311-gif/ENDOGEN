"""Offline v0.8 conversation-boundary mutations. No model or state files."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import bug2eval03 as harness
else:
    import bug2eval03 as harness

adapter = harness.adapter
ARCHIVE = adapter.ROOT / "evidence/bug2eval08"
SOURCE = "endogen/scope08.py"
SOURCE_SHA256 = "d6bc821d013c1e3f1ea3a33cc6c0c6212893a9a92da3a78414761559952a10f3"
CASES = {
    "scope_opt_in": (
        "scope08.py", 'if not enabled or line.startswith("/"):', 'if line.startswith("/"):',
        """from endogen.scope08 import translate
for message in ("Remember that my favorite drink is green tea.",
                "What is my favorite drink?", "Update my favorite drink to cocoa!",
                "Forget my favorite drink."):
    if translate(message, False) != message:
        raise AssertionError("scope_opt_in regression")
if translate("Remember that my favorite drink is green tea.", True) != "/teach favorite drink green tea":
    raise AssertionError("scope_opt_in regression")
if translate("/chat What is my favorite drink?", True) != "/chat What is my favorite drink?":
    raise AssertionError("scope_opt_in regression")
"""),
    "scope_correction": (
        "scope08.py", '("replace", rf"update ', '("teach", rf"update ',
        """from endogen.scope08 import translate
cases = (
    ("Remember that my favorite drink is green tea.", "/teach favorite drink green tea"),
    ("Update my favorite drink to cocoa!", "/replace favorite drink cocoa!"),
    ("Update the color of project sky to blue blue.", "/replace sky color blue blue"),
    ("Forget the color of project sky.", "/forget sky color"),
)
for request, expected in cases:
    if translate(request, True) != expected:
        raise AssertionError("scope_correction regression")
"""),
    "scope_ambiguity": (
        "scope08.py", 'or key in _UNCLEAR or', 'or',
        """from endogen.scope08 import Clarify, translate
for request in ("What is its color?", "What color did I save for project it?",
                "Forget the color of project that.", "Update the color of project it to blue.",
                "What is the color of project favorite?"):
    try:
        translate(request, True)
    except Clarify:
        continue
    raise AssertionError("scope_ambiguity regression")
if translate("What color did I save for project sky?", True) != "/query sky color":
    raise AssertionError("scope_ambiguity regression")
"""),
    "scope_nonuse": (
        "scope08.py", 'return "/chat " + line', 'return "/query sky color"',
        """from endogen.scope08 import translate
for request in ("What color is the sky?", "Name a flower.", "The sky looks blue."):
    if translate(request, True) != "/chat " + request:
        raise AssertionError("scope_nonuse regression")
if translate("What is the color of project sky?", True) != "/query sky color":
    raise AssertionError("scope_nonuse regression")
"""),
}

def check(root=ARCHIVE, *, capture=False, execute=False):
    """Pin complete standalone source, both workspaces, protected tests and verdicts."""
    adapter.require(adapter.sha((adapter.ROOT/SOURCE).read_bytes()) == SOURCE_SHA256,
                    "Unexpected conversation scope source")
    with patch.object(harness, "CONTROLS", CASES):
        report = harness.check(root, capture=capture, execute=execute)
    for name, row in report["cases"].items():
        meta = json.loads((root/name/"metadata.json").read_bytes())
        title = f"ENDOGEN {name} · injected functional control"
        adapter.require(meta["title"] == title and (root/name/"prompt.md").read_bytes() == (title+"\n").encode()
                        and meta["source"] == dict(kind="directory_pair", before="before", after="after",
                                                   changed_files=[SOURCE])
                        and meta["expected"] == dict(before="fail", after="pass", verify_exit_code=0)
                        and row["after"]["module_sha256"] == SOURCE_SHA256
                        and row["kind"] == "controlled mutation", "Source label or verdict drift")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Offline Bug2Eval checkout at " + adapter.PIN)
    parser.add_argument("--capture", type=Path, help="Nonexistent directory for a new fixture copy")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    report = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case in report["cases"]:
        print(case, "controlled mutation rejected, reference passed")
