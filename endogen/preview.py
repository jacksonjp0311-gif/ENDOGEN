"""Preview the English grammar locally without opening a model or any saved stream."""
import argparse
import json
import sys

from .ask import canonicalize
from .dialog import AmbiguousQuestion, translate
from .requests07 import normalize, ambiguous
from .routing11 import assess
from .scope08 import Clarify


def preview(line, enabled=False):
    """Inspect intent only. Token limits, actual presence and admission need the live session."""
    try:
        request, lead, enabled = assess(line, enabled)
        value = translate(normalize(request))
        try:
            command = canonicalize(value)
        except ValueError:
            if value.startswith("/ask ") and ambiguous(value[5:]):
                raise Clarify("Name one key and one relation.") from None
            raise
        action, _, args = command.partition(" ")
        if not command:
            raise ValueError("Empty request")
        if not action.startswith("/"):
            args = command
            action = "/complete"
            command = action + " " + command
        if action in ("/teach","/replace","/query","/forget"):
            fields = args.split(maxsplit=2)
            if len(fields) != (3 if action in ("/teach","/replace") else 2) or not all(
                    w.isalpha() for w in fields[:2]):
                raise ValueError("Expected one alphabetic key and relation, then a value for a write.")
            category = ("contextual" if lead else "direct") if action == "/query" else "change"
        elif action in ("/chat","/complete") and args.strip():
            category = "bypass"
        elif action == "/scope":
            category = "scope"
        elif action in ("/reset","/status","/rollback","/quit","/help") and not args:
            category = "change" if action == "/rollback" else "control"
        else:
            raise ValueError("Unsupported or incomplete request")
        return dict(category=category, command=command, enabled=enabled, lead=lead)
    except (Clarify, AmbiguousQuestion) as exc:
        return dict(category="clarify", command="clarify", enabled=enabled, reason=str(exc))
    except ValueError as exc:
        return dict(category="invalid", command=None, enabled=enabled, reason=str(exc))


def run(source, sink, machine=False):
    enabled = False
    if not machine:
        print("Preview only. No facts are read or saved. Try /scope on. Type /quit to exit.", file=sink)
    for line in source:
        result = preview(line, enabled)
        enabled = result["enabled"]
        if machine:
            print(json.dumps(result), file=sink, flush=True)
        else:
            detail = result.get("reason") or result["command"]
            mode = "on" if enabled else "off"
            print(f"Scope {mode}  |  {result['category']}  |  {detail}", file=sink, flush=True)
        if result["command"] == "/quit":
            break


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="one preview record per line")
    options = ap.parse_args()
    run(sys.stdin, sys.stdout, options.json)


if __name__ == "__main__":
    main()
