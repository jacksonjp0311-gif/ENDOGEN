"""Optional offline checks of explicit question canonicalization. No model access."""
import argparse
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import bug2eval03 as harness
else:
    import bug2eval03 as harness

ARCHIVE = harness.adapter.ROOT / "evidence/bug2eval04"
CONTROLS = {
    "ask_binding": (
        "ask.py", 'return f"/query {key} {relation}"', 'return f"/query {relation} {key}"',
        """from endogen.ask import canonicalize

for question, expected in (
    ("/ask What is the color of cedar?", "/query cedar color"),
    ("/ask Which size does tulip have?", "/query tulip size"),
):
    if canonicalize(question) != expected:
        raise AssertionError("ask_binding regression")
"""),
    "ask_boundary": (
        "ask.py", "        return line", "        question = line",
        """from endogen.ask import canonicalize

for text in ("What is the color of cedar?", "Which size does tulip have?"):
    if canonicalize(text) != text:
        raise AssertionError("ask_boundary regression")
    try:
        canonicalize("/ask " + text + " Another question?")
    except ValueError:
        pass
    else:
        raise AssertionError("ask_boundary regression")
"""),
}


def check(root=ARCHIVE, *, capture=False, execute=False):
    """Scope the two controls to one invocation of the earlier offline harness."""
    with patch.object(harness, "CONTROLS", CONTROLS):
        return harness.check(root, capture=capture, execute=execute)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Trusted Bug2Eval checkout at " + harness.adapter.PIN)
    parser.add_argument("--capture", type=Path, help="New destination for the two snapshot pairs")
    args = parser.parse_args()
    harness.adapter.setup(args.checkout)
    report = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case in report["cases"]:
        print(case, "expected assertion detected, reference passed")
