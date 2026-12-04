"""One isolated, supervised v0.5 smoke. Labels are used only for offline scoring."""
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
from tools.smoke import GATE_HASH, LIMIT, monitor, record
from tools.smoke02 import controls
from tools.smoke03 import vector

PIN = "9a6a45fc8b20558a39ad5ddeec5a33cca31eafbf"
MANIFEST = "1a11b709045112192852be9b974d1c8fdd30be09ee57431ed89216911f8e70c4"


def reference_package(root, work):
    """Import only pinned v0.4 package bytes from a trusted local checkout."""
    import importlib
    import importlib.util
    proof = (ROOT/"evidence/v0.4.0/sha256.json").read_bytes()
    if sha256(proof).hexdigest() != MANIFEST:
        raise ValueError("Unexpected v0.4 manifest")
    folder = Path(work)/"ref04"
    folder.mkdir()
    for path, digest in json.loads(proof).items():
        if path.startswith("endogen/"):
            data = (root/path).read_bytes()
            if sha256(data).hexdigest() != digest:
                raise ValueError("Unexpected comparator module " + path)
            (folder/Path(path).name).write_bytes(data)
    name = "_endogen_control04"
    spec = importlib.util.spec_from_file_location(name, folder/"__init__.py")
    package = importlib.util.module_from_spec(spec)
    sys.modules[name] = package
    spec.loader.exec_module(package)
    return importlib.import_module(name+".engine")


GROUPS = (("oak", "tan tan", "comet", "lime!", "purple;"),
          ("island", "navy navy", "lantern", "rose...", "coral!"))
PROSE = (("The musician tuned the", " guitar"), ("The bus stopped at the", " station"),
         ("A warm scarf kept out the", " cold"), ("A tiny seed grew into a", " plant"))
CHAT = ("Thanks for the tip! My favorite part of the walk was the",
        "Good morning! I made a fresh pot of")
CASES = ("initial", "other", "latest", "retained")


def ask(key, alternate=False, relation="color"):
    if alternate:
        return f"/ask What is {key}'s {relation}?"
    return f"/ask What {relation} is {key}?"


def untouched(rt, text):
    from endogen.relevance import parse
    qs = [parse("/query " + g[i] + " color", text).query for g in GROUPS for i in (0, 2)]
    out = {q: [] for q in qs}
    for _ in range(4):
        logits = rt.native([(*q, *out[q]) for q in qs])
        for q, token in zip(qs, logits.argmax(1).tolist(), strict=True):
            out[q].append(token)
    return out


from tools.smoke04 import historical, op, snapshot


def read(trace, g, case, key, app, gate, old, unassisted, comparator):
    from endogen.cli import dispatch
    from endogen.relevance import parse
    line, canonical = ask(key, (g+CASES.index(case)) % 2), f"/query {key} color"
    before = snapshot(app)
    fresh, reference = [], []
    # Separate reset forwards from the real console and the unchanged v0.2 execution path.
    reply = dispatch(app, line, lambda p,h,d,z: fresh.append((h,d,z)))
    mid = snapshot(app)
    control = comparator()
    if snapshot(control) != mid:
        raise RuntimeError("Mismatched v0.4 bank")
    baseline = control.execute(canonical, observe=lambda p,h,d,z: reference.append((h,d,z)))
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
    prompt = CHAT[g]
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
        ref04 = reference_package(args.reference, tmp)
        text = Text(rt.base.store.meta)
        reader = Reader(rt)
        original = ref04.Reader.__new__(ref04.Reader)
        original.factor = reader.factor

        def comparator():
            return ref04.Session(rt, text, Path(tmp), f"fresh-{g}", tokens=1, reader=original)

        # Both frozen readers use the same derived Cholesky factor.
        old = RawReader.__new__(RawReader)
        old.factor = reader.factor
        record(trace, kind="load", comparator=PIN, seconds=time.monotonic()-start, model=rt.model_sha256,
               library=rt.library_sha256, gate=GATE_HASH, metric=digest(reader.factor),
               torch=str(torch.__version__), python=sys.version.split()[0], threads=torch.get_num_threads(),
               frozen=not any(p.requires_grad for p in rt.base.parameters()))
        reset = rt.verify_reset(text.encode("A light breeze"), text.encode("The quiet hills"),
                                parse("/query oak color", text).query)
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
            op(trace, g, app, f"/ask What color is {key} or {other}?")
            op(trace, g, app, "/teach tower\tcolor gold")
            op(trace, g, app, "/correct tower color gold")
            donors = {}
            for case, name in (("initial", key), ("other", other)):
                donors[case] = read(trace, g, case, name, app, gate, old, unassisted, comparator)
            op(trace, g, app, f"/correct {key} color {revised}")
            op(trace, g, app, "/reload")
            app = reopen(g)
            for case, name in (("latest", key), ("retained", other)):
                donors[case] = read(trace, g, case, name, app, gate, old, unassisted, comparator)
            op(trace, g, app, "/rollback")
            op(trace, g, app, ask("tower"))
            op(trace, g, app, ask(key, True, "size"))
            op(trace, g, app, ask(GROUPS[1-g][2]))
            for j in (0, 1):
                prose(trace, g, j, app, donors)
            app = reopen(g, tokens=2)
            chat(trace, g, key, app)
            op(trace, g, app, f"/forget {key} color")
            op(trace, g, app, "/reload")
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
    for name in ("model", "ggml-lib", "gate", "out", "reference"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--python", type=Path, default=sys.executable, help="Offline CPU PyTorch interpreter")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.worker:
        execute(options)
    else:
        sys.exit(supervise(options))
