"""Offline single-turn Qwen with optional authorized conversational memory."""
import argparse
import json
from pathlib import Path
import sys

from . import cli, scope08, context09, intent10
from .backbone import FrozenQwen
from .lifecycle10 import Session, explain as describe
from .line import validate
from .stages import STAGES, unsupported
from .text import Text

HELP = ("Use a definite Remember, Correct, Update or Forget directive for saved changes.\n"
        "Tentative requests may need clarification. /rollback undoes one retained write.\n"
        "Try 'Which dessert do I usually pick?' or 'Where is the meeting for project cedar?'\n"
        "Use --explain to see the decision reason.\n\n") + context09.HELP + "\n\n" + scope08.HELP + "\n\nExplicit commands (available in both modes)\n" + cli.HELP


def _enabled(session):
    # The volatile mode belongs to one local session. It never enters the bank.
    return getattr(session, "_conversation_scope", False) is True


def dispatch(session, line, observe=None):
    return describe(_dispatch(session, line, observe))


def _dispatch(session, line, observe=None):
    """Validate the whole turn before authorizing any translation or mode change."""
    try:
        line = validate(line).strip()
        first, _, rest = line.partition(" ")
        if first == "/scope":
            mode = rest.strip()
            if mode not in ("", "on", "off"):
                return unsupported("Use /scope, /scope on or /scope off.")
            if mode:
                session._conversation_scope = mode == "on"
            marks = dict.fromkeys(STAGES, "skipped")
            marks["parse"] = "scope"
            return dict(status="scope", enabled=_enabled(session), diagnostics=marks)
        request, lead = intent10.route(line, _enabled(session))
    except scope08.Clarify as exc:
        result = unsupported(str(exc))
        result["diagnostics"]["parse"] = "ambiguous"
        return result
    except ValueError as exc:
        return unsupported(str(exc))

    # Only explicit slash commands or complete, authorized directives may mutate.
    if (not line.startswith("/") and request.startswith(("/teach ", "/replace ", "/forget ", "/rollback"))
            and (not _enabled(session) or first.lower() not in ("remember","update","correct","forget"))):
        return unsupported("An explicit change instruction is required.")
    result = cli.dispatch(session, request, observe)
    if result["status"] in ("answer", "abstain"):
        result["intent"] = "contextual" if lead else "direct"
        if lead:
            result["use"] = lead
    if result["status"] == "answer":
        result["source"] = "remembered_assertion"
    elif result["status"] == "completion":
        result["source"] = "frozen_model"
    elif result["status"] == "help":
        result["text"] = HELP
    return result


def _message(result):
    if result["status"] == "scope":
        if result["enabled"]:
            return ("Conversational memory is on for this session. Use explicit Remember, Update "
                    "or Forget directives. Other chat goes to Qwen. Use /scope off to exit.")
        return "Conversational memory is off. Explicit slash commands remain available."
    if result["status"] == "answer":
        value = json.dumps(result["text"], ensure_ascii=True)
        if result.get("use"):
            return (f"{result['use']} from your saved assertion (unverified)  "
                    f"{value}  ({result['seconds']:.2f} s)")
        return f"Saved in this stream (unverified)  {value}  ({result['seconds']:.2f} s)"
    if result["status"] == "help":
        return HELP
    if result.get("diagnostics", {}).get("parse") == "ambiguous":
        return "Please clarify. " + result["reason"]
    return cli._message(result)


def run(session, source, sink, *, interactive=False, machine=False, explain=False):
    if interactive:
        print(HELP, file=sink)
    errors = False
    while True:
        if interactive:
            print("endogen [scope on]> " if _enabled(session) else "endogen> ",
                  end="", file=sink, flush=True)
        line = source.readline()
        if not line:
            break
        result = dispatch(session, line)
        errors |= result["status"] in ("error", "rejected")
        if machine:
            print(json.dumps(result, allow_nan=False), file=sink, flush=True)
        elif result["status"] != "quit":
            print(_message(result), file=sink)
            if explain and result["status"] != "help":
                for label, value in result["lifecycle"].items():
                    print(f"  {label:<14} {value}", file=sink)
                for detail in cli._explain(result):
                    print(detail, file=sink)
        if result["status"] == "quit":
            break
    return int(errors and not interactive)


def main():
    p = argparse.ArgumentParser(description=__doc__, epilog="Use /scope on to opt in, /help for examples.")
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--ggml-lib", type=Path, required=True)
    p.add_argument("--state-dir", type=Path, required=True)
    p.add_argument("--stream", required=True)
    p.add_argument("--threads", type=int, default=8)
    p.add_argument("--tokens", type=int, default=4, help="Prose and chat generation limit (1Ã¢â‚¬â€œ16)")
    p.add_argument("--json", action="store_true", help="Emit one result object per line")
    p.add_argument("--explain", action="store_true", help="Show stage diagnostics in the human console")
    a = p.parse_args()
    try:
        with FrozenQwen(a.model, a.ggml_lib, a.threads) as rt:
            session = Session(rt, Text(rt.base.store.meta), a.state_dir, a.stream, tokens=a.tokens)
            return run(session, sys.stdin, sys.stdout, interactive=sys.stdin.isatty() and not a.json,
                       machine=a.json, explain=a.explain)
    except (OSError, RuntimeError, ValueError) as exc:
        p.error(str(exc))
