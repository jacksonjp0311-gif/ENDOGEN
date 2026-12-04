"""Bounded v0.7 evaluation. Reuses the pinned v0.6 worker and monitor conventions."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.ledger06 import reject_replay
from tools.panel07 import PANEL, schedule
from tools.monitor06 import supervise
from tools.smoke03 import vector
from tools.smoke06 import append, snapshot


def fresh(root=ROOT):
    seen = set()
    for file in (root / "evidence").glob("*/trace.jsonl"):
        for raw in file.read_bytes().splitlines():
            row = json.loads(raw)
            for field in ("prompt", "line", "canonical"):
                if isinstance(row.get(field), str):
                    seen.add(row[field])
    proposed = [line for _, case, line in schedule()
                if case in ("initial","latest","related","unrelated","prose","teach","replace","absent")]
    proposed += [q for row in PANEL for q in row[-2:]]
    reject_replay(list(seen), proposed)


def renderer(text, meta):
    """Independent control for the locally pinned GGUF, no application framing code."""
    from hashlib import sha256
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    from tokenizers import AddedToken
    template = meta["tokenizer.chat_template"]
    if sha256(template.encode()).hexdigest() != "e84f32a23fdda27689f868aa4a1a5621f41133e51a48d7f3efcbea2839574259":
        raise ValueError("Template drift")
    render = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True,
                                           extensions=["jinja2.ext.loopcontrols"]).from_string(template).render
    bpe = deepcopy(text.bpe)
    vocab = meta["tokenizer.ggml.tokens"]
    bpe.add_special_tokens([AddedToken(vocab[i], normalized=False, special=True)
                            for i in range(248044, 248077)])

    def ids(message):
        rendered = render(messages=[dict(role="user", content=message)], add_generation_prompt=True,
                          enable_thinking=False, tools=None)
        return bpe.encode(rendered, add_special_tokens=False).ids
    return ids


def ordinary(rt, text, prefix, cap, frames, trace, inputs):
    tokens, pairs = [], []
    for i in range(cap):
        z = rt.native([(*prefix, *tokens)])[0]
        tokens.append(int(z.argmax()))
        if i < len(frames):
            _, d, actual = frames[i]
            pairs.append(dict(base=vector(trace,z), live=vector(trace,actual),
                              max_error=float((z-actual).abs().max()), applied=float(d.norm())))
        if tokens[-1] in text.end:
            break
    ended = tokens[-1] in text.end
    display = text.decode(tokens[:-1] if ended and cap > 1 else tokens)
    return dict(prefix=prefix, tokens=tokens, pairs=pairs, text=display,
                inputs=inputs, stop="end" if ended else "limit")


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
        class ObservedQwen(FrozenQwen):
            capture = None

            def residuals(self, chunks):
                if self.capture is not None:
                    chunks = list(chunks)
                    self.capture.extend(list(row) for row in chunks)
                return super().residuals(chunks)

        with tempfile.TemporaryDirectory() as temp, torch.no_grad(), ObservedQwen(
                args.model, args.ggml_lib, 8, deadline=deadline) as rt:
            text = Text(rt.base.store.meta)
            render = renderer(text, rt.base.store.meta)
            emit("load", model=rt.model_sha256, library=rt.library_sha256, template=TEMPLATE_SHA256,
                 threads=torch.get_num_threads(), python=sys.version.split()[0], torch=str(torch.__version__),
                 frozen=not any(p.requires_grad for p in rt.base.parameters()))
            current = "reset_check"
            result = rt.verify_reset(text.encode("Cool summer rain"), text.encode("Soft winter light"),
                                     parse("/query grass color", text).query)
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
                chat = case in ("related", "unrelated")
                if chat or case in ("initial", "latest", "absent"):
                    apps[g] = session(g, 16 if chat else 1)
                app = apps[g]
                before = snapshot(app)
                frames = []
                inputs = []
                rt.capture = inputs if chat or case == "prose" else None
                try:
                    reply = dispatch(app, line, lambda p,h,d,z: frames.append((h,d,z)))
                finally:
                    rt.capture = None
                row = dict(case_id=current, line=line, before=before, after=snapshot(app), reply=reply)
                if reply["status"] == "error" and case not in ("ambiguous","incomplete"):
                    emit("failed_case", **row)
                    raise RuntimeError("Console error")
                if case in ("initial", "latest"):
                    donors[g,case] = [d for h,d,z in frames]
                    row["donors"] = [vector(trace, d) for d in donors[g,case]]
                if chat or case == "prose":
                    prefix = render(line.removeprefix("/chat ")) if chat else text.encode(line)
                    row["control"] = ordinary(rt, text, prefix, app.tokens, frames, trace, inputs)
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
