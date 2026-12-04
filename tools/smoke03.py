"""Preservation lab derived from the pinned v0.2 smoke. Run with a psutil supervisor and CPU PyTorch worker."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.smoke import GATE_HASH, LIMIT, monitor, record

from tools.smoke02 import GROUPS, PROSE, command, controls, diagnose, untouched


def vector(trace, tensor):
    """Save one synthetic CPU float32 output or displacement per distinct hash."""
    import gzip
    import torch
    if tensor.dtype != torch.float32 or not torch.isfinite(tensor).all():
        raise ValueError("Invalid diagnostic tensor")
    data = tensor.contiguous().numpy().astype("<f4", copy=False).tobytes()
    key = hashlib.sha256(data).hexdigest()
    folder = trace.parent / "vectors"
    folder.mkdir(exist_ok=True)
    path = folder / (key + ".f32.gz")
    if not path.exists():
        path.write_bytes(gzip.compress(data, compresslevel=3, mtime=0))
    return key


def question(trace, group, case, app, gate, old, unassisted, name, answer):
    from endogen.cli import dispatch
    from endogen.reader import digest
    from endogen.relevance import parse
    line = "/query " + name + " color"
    snapshots = []
    reply = dispatch(app, line, lambda p, h, d, z: snapshots.append((h, d, z)))
    if reply["status"] != "answer":
        record(trace, kind="failed_query", group=group, case=case, result=reply)
        raise RuntimeError("Unexpected abstention")
    q = parse(line, app.text).query
    out, steps = controls(app.rt, app.open_bank(), gate, old, q, reply, snapshots)
    out.update(repaired=reply["tokens"], untouched=unassisted[q])
    # Observe labels only once *all* unrestricted continuations have been chosen.
    target = app.text.encode(" " + answer)
    decoded = app.text.decode(target)
    diagnostics = diagnose(app.rt, old.factor, reply, snapshots, out, steps, target)
    donor, old_donor = snapshots[0][1], steps[0][2]
    # Keep the two actual vectors per matched position only in this offline lab.
    pair = (snapshots[1][1], steps[1][2]) if min(len(snapshots), len(steps)) > 1 else None
    later = []
    if pair is not None:
        later = [vector(trace, d) for d in pair]
    record(trace, kind="recall", second=later, group=group, case=case, command=line, query=q, target=target,
           decoded_target=decoded, roundtrip=decoded==" "+answer, predictions=out, reply=reply,
           diagnostics=diagnostics, donor_sha256=digest(donor), donor_norm=float(donor.norm()),
           raw_donor_sha256=digest(old_donor), raw_donor_norm=float(old_donor.norm()))
    return (donor, old_donor), pair


def prose(trace, group, j, app, first, later):
    from endogen.cli import dispatch
    from endogen.reader import digest
    from endogen.diagnostics import distortion
    rt, text = app.rt, app.text
    donor, old_donor = first
    prompt, suffix = PROSE[group*2+j]
    captures = []
    result = dispatch(app, prompt, lambda p, h, d, z: captures.append((h, d, z)))
    if result["status"] != "completion":
        record(trace, kind="failed_prose", group=group, case=j, result=result)
        raise RuntimeError("Unexpected prose route")
    h, _, auto = captures[0]
    base = rt.native([text.encode(prompt)])[0]
    forced = rt.head(h + donor)[0]
    historical = rt.head(h + old_donor)[0]
    target = text.encode(suffix)
    if len(target) != 1 or text.encode(prompt+suffix) != text.encode(prompt)+target:
        raise ValueError("Prose target boundary mismatch")
    y = target[0]
    # No rescaling or recipient-dependent selection. Never feed these logits back.
    from endogen.preservation import decompose
    probes = []
    for case, pair in later:
        if pair is None:
            continue
        for arm, d in zip(("repaired", "raw"), pair, strict=True):
            z = rt.head(h + d)[0]
            metrics = distortion(base, z, y, 32)
            decompose(metrics)
            probes.append(dict(case=case, arm=arm, donor_sha256=vector(trace, d),
                               donor_norm=float(d.norm()), actual_norm=float(((h+d)-h).norm()),
                               logits=vector(trace, z), metrics=metrics))
    vectors = {k: vector(trace, v) for k, v in (
        ("base", base), ("automatic", auto), ("forced", forced), ("raw_forced", historical),
        ("donor", donor), ("raw_donor", old_donor), ("recipient", h))}
    record(trace, kind="prose", vectors=vectors, second=probes, group=group, case=j, prompt=prompt, target=y, reply=result,
           base_top=int(base.argmax()), forced_top=int(forced.argmax()), raw_forced_top=int(historical.argmax()),
           automatic=distortion(base, auto, y), forced=distortion(base, forced, y, 32),
           raw_forced=distortion(base, historical, y, 32),
           max_auto_error=float((base-auto).abs().max()), donor_sha256=digest(donor),
           donor_norm=float(donor.norm()), actual_norm=float(((h+donor)-h).norm()),
           raw_donor_sha256=digest(old_donor), raw_donor_norm=float(old_donor.norm()),
           raw_actual_norm=float(((h+old_donor)-h).norm()))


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
    if hashlib.sha256(args.gate.read_bytes()).hexdigest() != GATE_HASH:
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
                                parse("/query robin color", text).query)
        record(trace, kind="reset", **reset)
        if reset["status"] != "PASS":
            raise ValueError("Failed reset")
        unassisted = untouched(rt, text)

        def open_stream(group):
            return Session(rt, text, Path(tmp), f"panel-{group}", tokens=1, reader=reader)

        # Populate all streams before checking cross-stream misses. The second
        # binding of every stream remains present throughout those checks.
        for g, (key, first, other, second, _) in enumerate(GROUPS):
            app = open_stream(g)
            command(trace, g, app, f"/teach {key} color {first}", "taught")
            command(trace, g, app, f"/teach {other} color {second}", "taught")
            command(trace, g, app, "/reset", "context_reset")

        for g, (key, first, other, second, revised) in enumerate(GROUPS):
            app = open_stream(g)
            command(trace, g, app, "/status", "ok")
            donors = [question(trace, g, "initial", app, gate, old, unassisted, key, first),
                      question(trace, g, "other", app, gate, old, unassisted, other, second)]
            original = app.open_bank().dumps()
            command(trace, g, app, f"/replace {key} color {revised}", "replaced")
            command(trace, g, app, "/reset", "context_reset")
            app = open_stream(g)
            _, latest = question(trace, g, "latest", app, gate, old, unassisted, key, revised)
            _, retained = question(trace, g, "retained", app, gate, old, unassisted, other, second)
            command(trace, g, app, "/rollback", "rolled_back")
            if app.open_bank().dumps() != original:
                raise RuntimeError("Rollback mismatch")
            command(trace, g, app, "/query lamp color", "abstain")
            command(trace, g, app, f"/query {key} size", "abstain")
            command(trace, g, app, f"/query {GROUPS[g-1][2]} color", "abstain")
            # Same two prose recipients and first-position donors as v0.2.
            # Second-position probes are paired by binding, never by result.
            for j, (first, second) in enumerate(donors):
                extra = [("initial", second), ("latest", latest)] if j == 0 else [
                    ("other", second), ("retained", retained)]
                prose(trace, g, j, app, first, extra)
            command(trace, g, app, f"/forget {key} color", "forgotten")
            command(trace, g, app, f"/query {key} color", "abstain")
            command(trace, g, app, "/status", "ok")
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
