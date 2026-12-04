"""One supervised study with a hard process boundary. Never resumes scored inputs."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.ledger06 import reject_replay
from tools.monitor06 import supervise
from tools.panel10 import schedule
from tools.smoke03 import vector
from tools.smoke06 import append, snapshot
from tools.smoke07 import ordinary, renderer
from tools.smoke08 import step


def fresh(root=ROOT):
    seen = set()
    for path in (root/"evidence").glob("*/trace.jsonl"):
        for row in map(json.loads, path.read_bytes().splitlines()):
            for k in ("line", "prompt", "canonical"):
                if isinstance(row.get(k), str):
                    seen.add(row[k])
    # Shared prompts in opposite streams deliberately test different state.
    proposed = {line for phase in ("before", "after") for _, _, line in schedule(phase)
                if not line.startswith("/") or line.startswith("/complete ")}
    proposed.update(x.removeprefix("/complete ") for x in tuple(proposed))
    reject_replay(list(seen), list(proposed))


def banks(apps):
    return [dict(active=snapshot(a), envelope=sha256(a.disk.path.read_bytes()).hexdigest(),
                 bytes=a.disk.footprint()) for a in apps]


def run_child(args):
    start = float(os.environ["ENDOGEN_START_MONOTONIC"])
    deadline = float(os.environ["ENDOGEN_DEADLINE_MONOTONIC"])
    trace = args.out/"trace.jsonl"
    phase = args.phase
    if deadline-start != 590 or not args.state.is_dir():
        raise ValueError("Invalid supervised context")
    # No numeric PID or private path goes in published evidence.
    identity = sha256(f"{start}/{os.getpid()}/{time.time_ns()}".encode()).hexdigest()
    def emit(kind, **fields):
        append(trace, kind=kind, phase=phase, elapsed=time.monotonic()-start,
               cpu=time.process_time(), process=identity, **fields)
    current = "startup"
    emit("start")
    try:
        import torch
        from endogen.backbone import FrozenQwen
        from endogen.chat import TEMPLATE_SHA256
        from endogen.console import dispatch, _message
        from endogen.lifecycle10 import Session
        from endogen.engine import Session as Reference
        from endogen import cli, context09
        from endogen.reader import Reader
        from endogen.relevance import parse
        from endogen.text import Text
        torch.set_num_interop_threads(1)
        torch.use_deterministic_algorithms(True)

        class Observed(FrozenQwen):
            capture = None

            def residuals(self, chunks):
                if self.capture is not None:
                    chunks = list(chunks)
                    self.capture.extend(list(row) for row in chunks)
                return super().residuals(chunks)

        with torch.no_grad(), Observed(args.model, args.ggml_lib, 8, deadline=deadline) as rt:
            text = Text(rt.base.store.meta)
            render = renderer(text, rt.base.store.meta)
            emit("load", model=rt.model_sha256, library=rt.library_sha256, template=TEMPLATE_SHA256,
                 threads=torch.get_num_threads(), python=sys.version.split()[0], torch=str(torch.__version__),
                 frozen=not any(p.requires_grad for p in rt.base.parameters()))
            if phase == "before":
                current = "reset_check"
                result = rt.verify_reset(text.encode("Bright autumn leaves"), text.encode("Small garden birds"),
                                         parse("/query favorite dessert", text).query)
                emit("reset_check", result=result)
                if result["status"] != "PASS":
                    raise RuntimeError("Reset check failed")
            reader = Reader(rt)
            apps = [Session(rt, text, args.state, "stream-"+str(g), tokens=1, reader=reader)
                    for g in range(3)]
            emit("banks", images=banks(apps))
            donors, ref_donors = {}, {}
            for g, case, line in schedule(phase):
                current = f"{g}/{case}"
                app = apps[g]
                app.tokens = 4 if case == "general" else 1
                before = banks(apps)
                frames, inputs = [], []
                rt.capture = inputs
                try:
                    reply = dispatch(app, line, lambda p,h,d,z: frames.append((h,d,z)))
                finally:
                    rt.capture = None
                row = dict(case_id=current, line=line, before=before, after=banks(apps), reply=reply,
                           display=_message(reply), forwards=len(inputs), observations=len(frames),
                           active=any(float(d.norm()) > 0 for _,d,_ in frames))
                if reply["status"] == "answer":
                    if case == "latest":
                        donors[g] = [d for _,d,_ in frames]
                    row["reads"] = [dict(prefix=x, recipient=vector(trace,h),
                                         base=vector(trace,rt.head(h)[0]), **step(trace,h,d,z))
                                    for x,(h,d,z) in zip(inputs,frames,strict=True)]
                if case == "latest":
                    # Run the pinned v0.9 translator, command dispatcher, native session and
                    # unmodified reader on the same state. Never feed it a candidate prefix.
                    command, lead = context09.route(line, True)
                    old = Reference(rt, text, args.state, "stream-"+str(g), tokens=1, reader=reader)
                    old_frames, old_inputs = [], []
                    rt.capture = old_inputs
                    try:
                        reference = cli.dispatch(old, command, lambda p,h,d,z: old_frames.append((h,d,z)))
                    finally:
                        rt.capture = None
                    ref_donors[g] = [d for _,d,_ in old_frames]
                    data = [dict(prefix=x, recipient=vector(trace,h), base=vector(trace,rt.head(h)[0]),
                                 **step(trace,h,d,z)) for x,(h,d,z) in zip(old_inputs,old_frames,strict=True)]
                    row["reference"] = dict(reply=reference, command=command, lead=lead, reads=data,
                                            after=banks(apps))
                if case in ("general","prose"):
                    prefix = render(line) if case == "general" else text.encode(line.removeprefix("/complete "))
                    row["control"] = ordinary(rt, text, prefix, app.tokens, frames, trace, inputs)
                if case == "prose" and frames:
                    h = frames[0][0]
                    row.update(recipient=vector(trace,h), forced=[])
                    # Diagnostics follow generation. These directions never enter the console.
                    for owner, pos in ((g,0), (g,1), ((g+1)%3,0)):
                        if len(donors.get(owner, ())) > pos:
                            d = donors[owner][pos]
                            old_d = ref_donors[owner][pos]
                            row["forced"].append(dict(owner=owner, position=pos,
                                                      reference=step(trace,h,old_d,rt.head(h+old_d)[0]),
                                                      **step(trace,h,d,rt.head(h+d)[0])))
                emit("case", **row)
        emit("closed")
    except BaseException as exc:
        emit("interrupted", case_id=current, error_type=type(exc).__name__)
        raise


def boundary(root, after):
    files = list(root.iterdir())
    if not after and files:
        raise ValueError("Expected virgin directory")
    if after:
        if sorted(p.suffix for p in files) != [".bank"]*3 + [".lock"]*3:
            raise ValueError("Unexpected handoff files")
        if any(not p.is_file() or p.is_symlink() or p.stat().st_size !=
               (1031449 if p.suffix == ".bank" else 0) for p in files):
            raise ValueError("Unexpected stream size")
    return sorted(sha256(p.read_bytes()).hexdigest() for p in files if p.suffix == ".bank")


def coordinate(args):
    trace = args.out/"trace.jsonl"
    if trace.exists():
        raise ValueError("No retries")
    start = float(os.environ["ENDOGEN_START_MONOTONIC"])
    with tempfile.TemporaryDirectory() as state:
        for phase in ("before","after"):
            digests = boundary(Path(state), phase == "after")
            # subprocess.wait returns only after the previous interpreter has exited.
            proc = subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()),
                                     *sys.argv[1:], "--phase", phase, "--state", state])
            code = proc.wait()
            append(trace, kind="exit", phase=phase, exit_code=code, incoming=digests,
                   child=sha256(f"{start}/{proc.pid}".encode()).hexdigest(),
                   elapsed=time.monotonic()-start)
            if code:
                return 1
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("python", "model", "ggml-lib", "out"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--phase", choices=("before","after"), help=argparse.SUPPRESS)
    p.add_argument("--state", type=Path, help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.worker:
        if args.phase:
            run_child(args)
            return 0
        return coordinate(args)
    fresh()
    args.out.mkdir(parents=True, exist_ok=False)
    return supervise([str(args.python), "-B", str(Path(__file__).resolve()), *sys.argv[1:], "--worker"],
                     args.out, dict(os.environ, OMP_NUM_THREADS="8", MKL_NUM_THREADS="8"))


if __name__ == "__main__":
    sys.exit(main())
