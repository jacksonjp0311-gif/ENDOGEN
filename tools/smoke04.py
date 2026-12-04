"""One isolated, supervised v0.4 smoke. Labels are used only for offline scoring."""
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
from tools.smoke import GATE_HASH, LIMIT as CAMPAIGN_LIMIT, monitor, record
from tools.smoke02 import controls
from tools.smoke03 import vector

LIMIT = CAMPAIGN_LIMIT - 7  # Round the failed pre-load launch (6.562 s) up.
GROUPS = (("maple", "pink pink", "pearl", "red!", "brown;"),
          ("candle", "gray gray", "harbor", "black...", "violet!"))
PROSE = (("A wooden clock hung on the", " wall"), ("The little boat sailed across the", " lake"),
         ("The baker placed the bread on a", " tray"), ("A silver spoon rested beside the", " cup"))
CASES = ("initial", "other", "latest", "retained")


def ask(key, alternate=False, relation="color"):
    if alternate:
        return f"/ask Which {relation} does {key} have?"
    return f"/ask What is the {relation} of {key}?"


def untouched(rt, text):
    from endogen.relevance import parse
    qs = [parse("/query " + g[i] + " color", text).query for g in GROUPS for i in (0, 2)]
    out = {q: [] for q in qs}
    for _ in range(4):
        logits = rt.native([(*q, *out[q]) for q in qs])
        for q, token in zip(qs, logits.argmax(1).tolist(), strict=True):
            out[q].append(token)
    return out


def historical(trace, rt):
    """Only the six fixed residual additions, no historical question forwards."""
    import torch
    from tools.lab03 import HERE, get_vector
    for row in map(json.loads, (HERE/"trace.jsonl").read_bytes().splitlines()):
        if row["kind"] != "prose":
            continue
        keys = row["vectors"]
        h, d = (torch.from_numpy(get_vector(HERE, keys[k], 2048).copy())[None]
                for k in ("recipient", "donor"))
        errors = {}
        for name, state in (("base", h), ("forced", h + d)):
            expected = torch.from_numpy(get_vector(HERE, keys[name], 248320).copy())
            errors[name] = float((rt.head(state)[0] - expected).abs().max())
        record(trace, kind="historical", group=row["group"], case=row["case"],
               donor=keys["donor"], norm=float(d.norm()), actual=float(((h+d)-h).norm()), errors=errors)


def snapshot(app):
    return sha256(app.open_bank().dumps()).hexdigest()


def op(trace, g, app, line):
    from endogen.cli import dispatch
    before = snapshot(app)
    response = dispatch(app, line)
    record(trace, kind="op", group=g, line=line, reply=response, before=before, after=snapshot(app))


def read(trace, g, case, key, app, gate, old, unassisted):
    from endogen.cli import dispatch
    from endogen.relevance import parse
    line, canonical = ask(key, (g+CASES.index(case)) % 2), f"/query {key} color"
    before = snapshot(app)
    fresh, reference = [], []
    # Separate reset forwards from the real console and the unchanged v0.2 execution path.
    reply = dispatch(app, line, lambda p,h,d,z: fresh.append((h,d,z)))
    mid = snapshot(app)
    baseline = app.execute(canonical, observe=lambda p,h,d,z: reference.append((h,d,z)))
    q = parse(canonical, app.text).query
    comparisons, _ = controls(app.rt, app.open_bank(), gate, old, q, baseline, reference)
    comparisons["untouched"] = unassisted[q]
    record(trace, kind="recall", group=g, case=case, line=line, canonical=canonical, query=q,
           reply=reply, baseline=baseline, controls=comparisons, before=before, mid=mid,
           after=snapshot(app), donors=[vector(trace, d) for _,d,_ in fresh],
           original=[vector(trace, d) for _,d,_ in reference],
           norms=[float(d.norm()) for _,d,_ in fresh])
    return [d for _,d,_ in fresh]


def prose(trace, g, j, app, donors):
    from endogen.cli import dispatch
    from endogen.diagnostics import distortion
    prompt, suffix = PROSE[2*g+j]
    frames = []
    before = snapshot(app)
    reply = dispatch(app, prompt, lambda p,h,d,z: frames.append((h,z)))
    h, auto = frames[0]
    base = app.rt.native([app.text.encode(prompt)])[0]
    source, later = (("initial", "latest") if j == 0 else ("other", "retained"))
    # Both recipient assignment and ordinal are fixed independently of scores.
    probes = []
    for case, pos in ((source, 0), (source, 1), (later, 1)):
        if len(donors[case]) > pos:
            d = donors[case][pos]
            probes.append((case, pos, d, app.rt.head(h + d)[0]))
    y, = app.text.encode(suffix)
    rows = [dict(source=c, position=p, donor=vector(trace, d), actual=float(((h+d)-h).norm()),
                 logits=vector(trace, z), metrics=distortion(base,z,y)) for c,p,d,z in probes]
    record(trace, kind="prose", group=g, case=j, prompt=prompt, target=y,
           reply=reply, before=before, after=snapshot(app), base=vector(trace,base),
           automatic=vector(trace,auto), recipient=vector(trace,h), probes=rows,
           metrics=distortion(base,auto,y))


def chat(trace, g, key, app):
    from endogen.cli import dispatch
    prompt = ask(key, g).removeprefix("/ask ")
    before = snapshot(app)
    frames = []
    reply = dispatch(app, prompt, lambda p,h,d,z: frames.append(z))
    unassisted, errors = [], []
    for z in frames:
        baseline = app.rt.native([(*app.text.encode(prompt), *unassisted)])[0]
        unassisted.append(int(baseline.argmax()))
        errors.append(float((baseline-z).abs().max()))
    record(trace, kind="chat", group=g, prompt=prompt, before=before, after=snapshot(app),
           reply=reply, untouched=unassisted, errors=errors)


def execute(args):
    start = time.monotonic()
    import torch
    from endogen.backbone import FrozenQwen
    from endogen.text import Text
    from endogen.engine import Session
    from endogen.reader import Reader, RawReader, digest
    from endogen.relevance import parse

    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    if sha256(args.gate.read_bytes()).hexdigest() != GATE_HASH:
        raise ValueError("Expected the original seed 201 B_gate checkpoint")
    gate = torch.load(args.gate, map_location="cpu", weights_only=True)["state"]["gate"]
    trace = args.out/"trace.jsonl"
    with torch.no_grad(), tempfile.TemporaryDirectory() as tmp, FrozenQwen(
            args.model, args.ggml_lib, 8, deadline=start+LIMIT-10) as rt:
        text = Text(rt.base.store.meta)
        reader = Reader(rt)
        # Both frozen readers use the same derived Cholesky factor.
        old = RawReader.__new__(RawReader)
        old.factor = reader.factor
        record(trace, kind="load", seconds=time.monotonic()-start, model=rt.model_sha256,
               library=rt.library_sha256, gate=GATE_HASH, metric=digest(reader.factor),
               torch=str(torch.__version__), python=sys.version.split()[0], threads=torch.get_num_threads(),
               frozen=not any(p.requires_grad for p in rt.base.parameters()))
        reset = rt.verify_reset(text.encode("A light breeze"), text.encode("The quiet hills"),
                                parse("/query maple color", text).query)
        record(trace, kind="reset", **reset)
        if reset["status"] != "PASS":
            raise ValueError("Failed reset")
        historical(trace, rt)
        unassisted = untouched(rt, text)

        def reopen(g, tokens=1):
            app = Session(rt, text, Path(tmp), f"fresh-{g}", tokens=tokens, reader=reader)
            record(trace, kind="open", group=g, state=snapshot(app))
            return app

        for g, (key, first, other, second, _) in enumerate(GROUPS):
            app = reopen(g)
            op(trace, g, app, f"/teach {key} color {first}")
            op(trace, g, app, f"/teach {other} color {second}")
            op(trace, g, app, "/reset")

        for g, (key, first, other, second, revised) in enumerate(GROUPS):
            app = reopen(g)
            op(trace, g, app, "/status")
            op(trace, g, app, f"/teach {key} color {second}")
            op(trace, g, app, ask(key) + " extra")
            donors = {}
            for case, name in (("initial", key), ("other", other)):
                donors[case] = read(trace, g, case, name, app, gate, old, unassisted)
            op(trace, g, app, f"/replace {key} color {revised}")
            op(trace, g, app, "/reset")
            app = reopen(g)
            for case, name in (("latest", key), ("retained", other)):
                donors[case] = read(trace, g, case, name, app, gate, old, unassisted)
            op(trace, g, app, "/rollback")
            op(trace, g, app, ask("tower"))
            op(trace, g, app, ask(key, True, "size"))
            op(trace, g, app, ask(GROUPS[1-g][2]))
            for j in (0, 1):
                prose(trace, g, j, app, donors)
            app = reopen(g, tokens=2)
            chat(trace, g, key, app)
            op(trace, g, app, f"/forget {key} color")
            app = reopen(g)
            op(trace, g, app, ask(key, True))
            op(trace, g, app, "/status")
        record(trace, kind="closed", cpu_seconds=time.process_time(), wall_seconds=time.monotonic()-start)


def supervise(args):
    import psutil  # Require the monitor dependency before spawning the worker.
    args.out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    child = subprocess.Popen([str(args.python), "-B", str(Path(__file__).resolve()), *sys.argv[1:], "--worker"],
                             env=dict(os.environ, OMP_NUM_THREADS="8", MKL_NUM_THREADS="8"))
    receipt = monitor(child, start, LIMIT, 48*1024**3)
    record(args.out/"resource.json", kind="supervisor", **receipt)
    return int(receipt["exit_code"] != 0 or receipt["reason"] != "exit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("model", "ggml-lib", "gate", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--python", type=Path, default=sys.executable, help="Offline CPU PyTorch interpreter")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.worker:
        execute(options)
    else:
        sys.exit(supervise(options))
