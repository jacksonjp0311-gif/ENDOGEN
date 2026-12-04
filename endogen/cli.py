"""Interactive, offline ENDOGEN console. No transcripts are retained."""
import argparse
import json
from pathlib import Path
import sys
from .ask import USAGE, canonicalize
from .backbone import FrozenQwen
from .chat import complete as single_turn
from .dialog import AmbiguousQuestion, USAGE as MORE_QUESTIONS, translate
from .engine import HELP as SESSION_HELP, Session
from .line import validate
from .requests07 import IncompleteRequest, USAGE as NEW_QUESTIONS, ambiguous, normalize
from .stages import execute, unsupported
from .text import Text

QUESTIONS = USAGE + "\n" + MORE_QUESTIONS + "\n" + NEW_QUESTIONS
HELP = (SESSION_HELP + "\n/correct KEY RELATION VALUE  replace an existing fact only"
        "\n/revise KEY RELATION = VALUE replace an existing fact only"
        "\n/reload                      reopen this stream, as with /reset"
        "\n/chat TEXT                   one Qwen turn, up to 52 tokens, no memory"
        "\n\nExplicit alternatives to /query\n" + QUESTIONS +
        "\n\nOrdinary text stays outside memory. Start with /teach bird color blue"
        "\nand try /ask What color is bird?  Use --explain for stage details.")


def _canonical(line):
    line = translate(normalize(validate(line)))
    try:
        return canonicalize(line)
    except ValueError:
        # Only diagnose alternatives after trying all valid v0.4 field names.
        if ambiguous(line.strip()[5:]):
            raise AmbiguousQuestion("Choose one key and one relation. Use /query KEY RELATION.") from None
        raise ValueError("Use one supported question form.\n" + QUESTIONS) from None


def dispatch(session, line, observe=None):
    try:
        request = _canonical(line)
    except ValueError as exc:
        result = unsupported(str(exc))
        if isinstance(exc, AmbiguousQuestion):
            result["diagnostics"]["parse"] = "ambiguous"
        elif isinstance(exc, IncompleteRequest):
            result["diagnostics"]["parse"] = "incomplete"
        return result
    command, _, message = request.strip().partition(" ")
    if command == "/chat":
        return single_turn(session, message, observe)
    result = execute(session, request, observe=observe)
    if result["status"] == "help":
        result["text"] = HELP
    return result


def _count(n, noun):
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def _message(result):
    status = result["status"]
    if status in ("answer", "completion"):
        label = "Memory" if status == "answer" else "Qwen"
        text = json.dumps(result["text"], ensure_ascii=True)
        return f"{label}  {text}  ({result['seconds']:.2f} s)"
    if status == "help":
        return HELP
    if status == "ok":
        return (f"Stream holds {_count(result['facts'], 'fact')} in {result['slots']} of "
                f"{result['capacity']} slots. State uses {result['state_bytes']:,} bytes. "
                f"File uses {result['disk_bytes']:,} bytes. Quarantined bindings {result['quarantined']}.")
    messages = {
        "taught": "Saved the new fact.",
        "replaced": "Replaced the existing fact.",
        "forgotten": "Forgot the fact and cleared undo.",
        "context_reset": "Cleared text context and reloaded this stream.",
        "rolled_back": "Restored the previous state and consumed undo.",
    }
    if status in messages:
        return (f"{messages[status]} {_count(result['facts'], 'fact')}, "
                f"{_count(result['slots'], 'slot')} in use.")
    reason = result.get("reason", status)
    if status == "abstain":
        if reason == "missing":
            return "No matching fact in this stream."
        return f"Memory abstained ({reason})."
    if status == "rejected":
        if reason == "exists":
            return "That fact already exists. Use /correct KEY RELATION VALUE to revise it."
        if reason == "missing":
            return "No matching fact. Use /teach KEY RELATION VALUE to add one."
        detail = " A binding was quarantined." if result.get("quarantine_changed") else ""
        return f"Write rejected ({reason}).{detail}"
    stage = result.get("diagnostics", {}).get("parse")
    label = {"ambiguous": "Ambiguous question", "incomplete": "Incomplete request",
             "unsupported": "Unsupported input"}.get(stage, "Error")
    return f"{label}. {reason}"


def _explain(result):
    for stage, state in result.get("diagnostics", {}).items():
        yield f"  {stage:<12} {state}"
    for index, step in enumerate(result.get("steps", ()), 1):
        stop = "stop" if step["stop"] else "continue"
        row = result["ordinals"][index-1]
        yield (f"  token {index}    bank top {row['bank_top']}, native top {row['native_top']}, "
               f"confidence {step['confidence']:.4f}, gain {step['gain']:.4f}, {stop}")


def run(session, source, sink, *, interactive=False, machine=False, explain=False):
    if interactive:
        print(HELP, file=sink)
    errors = 0
    while True:
        if interactive:
            print("endogen> ", end="", flush=True, file=sink)
        line = source.readline()
        if not line:
            break
        result = dispatch(session, line)
        if result["status"] in ("error", "rejected"):
            errors += 1
        if machine:
            print(json.dumps(result, allow_nan=False), file=sink, flush=True)
        elif result["status"] != "quit":
            print(_message(result), file=sink)
            if explain and result["status"] != "help":
                for detail in _explain(result):
                    print(detail, file=sink)
        if result["status"] == "quit":
            break
    return int(bool(errors) and not interactive)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--ggml-lib", type=Path, required=True)
    p.add_argument("--state-dir", type=Path, required=True)
    p.add_argument("--stream", required=True)
    p.add_argument("--threads", type=int, default=8)
    p.add_argument("--tokens", type=int, default=4, help="Prose and chat generation limit (1–16)")
    p.add_argument("--json", action="store_true", help="Emit one result object per line")
    p.add_argument("--explain", action="store_true", help="Show stage diagnostics in the human console")
    a = p.parse_args()
    try:
        with FrozenQwen(a.model,a.ggml_lib,a.threads) as rt:
            app = Session(rt,Text(rt.base.store.meta),a.state_dir,a.stream,tokens=a.tokens)
            return run(app, sys.stdin, sys.stdout, interactive=sys.stdin.isatty() and not a.json, machine=a.json,
                       explain=a.explain)
    except (OSError, RuntimeError, ValueError) as exc:
        p.error(str(exc))
