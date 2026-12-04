"""Interactive, offline ENDOGEN console. No transcripts are retained."""
import argparse
import json
from pathlib import Path
import sys
from .ask import USAGE, canonicalize
from .backbone import FrozenQwen
from .engine import HELP as SESSION_HELP, Session
from .text import Text

HELP = SESSION_HELP + "\nExplicit alternatives to /query\n" + USAGE


def dispatch(session, line, observe=None):
    try:
        result = session.execute(canonicalize(line), observe=observe)
        if result["status"] == "help":
            result["text"] = HELP
        return result
    except (ValueError, RuntimeError, OSError) as exc:
        return {"status":"error", "reason":str(exc)}


def run(session, source, sink, *, interactive=False, machine=False):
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
        elif result["status"] in ("answer","completion"):
            print(result["status"], json.dumps(result["text"],ensure_ascii=True),
                  f"({result['seconds']:.2f} s)", file=sink)
        elif result["status"] == "help":
            print(HELP, file=sink)
        elif result["status"] != "quit":
            print(json.dumps(result, allow_nan=False), file=sink)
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
    p.add_argument("--tokens", type=int, default=4, help="Prose continuation only (1–16)")
    p.add_argument("--json", action="store_true", help="Emit one result object per line")
    a = p.parse_args()
    try:
        with FrozenQwen(a.model,a.ggml_lib,a.threads) as rt:
            app = Session(rt,Text(rt.base.store.meta),a.state_dir,a.stream,tokens=a.tokens)
            return run(app, sys.stdin, sys.stdout, interactive=sys.stdin.isatty() and not a.json, machine=a.json)
    except (OSError, RuntimeError, ValueError) as exc:
        p.error(str(exc))
