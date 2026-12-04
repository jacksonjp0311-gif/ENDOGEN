"""Execute the fixed v0.6 study exactly once in a new offline directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.ledger06 import reject_replay
from tools.panel06 import PANEL, schedule
from tools.monitor06 import supervise
from tools.smoke03 import vector


def fresh():
    # Check actual archived case inputs, including the interrupted stream.
    seen = set()
    for file in (ROOT / "evidence").glob("*/trace.jsonl"):
        for raw in file.read_bytes().splitlines():
            row = json.loads(raw)
            for field in ("prompt", "line", "canonical"):
                if isinstance(row.get(field), str):
                    seen.add(row[field])
    for key, _, _, prose, chat in PANEL:
        reject_replay(list(seen), [prose, chat, "/chat "+chat, f"/query {key} color",
                                   f"/ask What color is {key}?", f"/ask What is {key}'s color?"])


def append(trace, **row):
    with trace.open("a", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(row, allow_nan=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def snapshot(app):
    return hashlib.sha256(app.open_bank().dumps()).hexdigest()


def ordinary(rt, text, g, case, frames, trace):
    prose, chat = PANEL[g][-2:]
    # Independent composition, never call the application's chat renderer.
    ids = ([248045,846,198,*text.encode(chat),248046,198,248045,74455,198,248068,271,248069,271]
           if case == "chat" else text.encode(prose))
    baseline, pairs = [], []
    for i in range(2 if case == "chat" else 1):
        z = rt.native([(*ids, *baseline)])[0]
        baseline.append(int(z.argmax()))
        if i < len(frames):
            h, d, actual = frames[i]
            pairs.append(dict(base=vector(trace, z), live=vector(trace, actual),
                              max_error=float((z-actual).abs().max()), applied=float(d.norm())))
        if baseline[-1] in text.end:
            break
    return dict(prefix=ids, tokens=baseline, pairs=pairs)


def worker(args):
    start = float(os.environ["ENDOGEN_START_MONOTONIC"])
    deadline = float(os.environ["ENDOGEN_DEADLINE_MONOTONIC"])
    trace = args.out/"trace.jsonl"
    if deadline-start != 590 or trace.exists():
        raise ValueError("Invalid or already started worker")
    current = "startup"

    def emit(kind, **fields):
        append(trace, kind=kind, elapsed=time.monotonic()-start, cpu=time.process_time(), **fields)

    emit("start")
    try:
        import torch
        from endogen.cli import dispatch
        from endogen.engine import Session
        from endogen.backbone import FrozenQwen
        from endogen.chat import TEMPLATE_SHA256
        from endogen.relevance import parse
        from endogen.text import Text
        torch.set_num_interop_threads(1)
        torch.use_deterministic_algorithms(True)
        with tempfile.TemporaryDirectory() as temp, torch.no_grad(), FrozenQwen(
                args.model, args.ggml_lib, 8, deadline=deadline) as rt:
            text = Text(rt.base.store.meta)
            emit("load", model=rt.model_sha256, library=rt.library_sha256, template=TEMPLATE_SHA256,
                 threads=torch.get_num_threads(), python=sys.version.split()[0], torch=str(torch.__version__),
                 frozen=not any(p.requires_grad for p in rt.base.parameters()))
            current = "reset_check"
            result = rt.verify_reset(text.encode("Bright morning fog"), text.encode("Quiet garden paths"),
                                     parse("/query piano color", text).query)
            emit("reset_check", result=result)
            if result["status"] != "PASS":
                raise RuntimeError("Reset check failed")
            current = "initialize"
            from endogen.reader import Reader
            reader = Reader(rt)
            def session(g, count=1):
                return Session(rt, text, Path(temp), "stream-"+str(g), tokens=count, reader=reader)
            apps = [session(g) for g in (0, 1)]
            emit("banks", empty=[snapshot(app) for app in apps])
            donors = {}
            for g, case, line in schedule():
                current = f"{g}/{case}"
                t = time.monotonic()
                if case in ("initial", "latest", "absent", "chat"):
                    apps[g] = session(g, 2 if case == "chat" else 1)
                app = apps[g]
                before = snapshot(app)
                frames = []
                reply = dispatch(app, line, lambda p,h,d,z: frames.append((h,d,z)))
                row = dict(case_id=current, line=line, before=before, after=snapshot(app), reply=reply)
                if reply["status"] == "error":
                    emit("failed_case", **row)
                    raise RuntimeError("Console error")
                if case in ("initial", "latest"):
                    donors[g,case] = [d for h,d,z in frames]
                    row["donors"] = [vector(trace, d) for d in donors[g,case]]
                if case in ("chat", "prose"):
                    row["control"] = ordinary(rt, text, g, case, frames, trace)
                if case == "prose":
                    h = frames[0][0]
                    row.update(recipient=vector(trace, h), forced=[])
                    for source, pos in (("initial",0), ("initial",1), ("latest",1)):
                        d = donors[g,source][pos]
                        row["forced"].append(dict(source=source, position=pos, donor=vector(trace,d),
                            norm=float(d.norm()), actual=float(((h+d)-h).norm()),
                            logits=vector(trace, rt.head(h+d)[0])))
                emit("case", seconds=time.monotonic()-t, **row)
        emit("closed")
    except BaseException as exc:
        emit("interrupted", case_id=current, error_type=type(exc).__name__)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("python", "model", "ggml-lib", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.worker:
        worker(args)
        return 0
    fresh()
    args.out.mkdir(parents=True, exist_ok=False)
    return supervise([str(args.python), "-B", str(Path(__file__).resolve()), *sys.argv[1:], "--worker"],
                     args.out, dict(os.environ, OMP_NUM_THREADS="8", MKL_NUM_THREADS="8"))


if __name__ == "__main__":
    sys.exit(main())
