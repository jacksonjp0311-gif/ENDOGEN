"""One fixed local regression smoke. Run with a psutil supervisor and CPU PyTorch worker."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.smoke import GATE_HASH, LIMIT, legacy, monitor, record

GROUPS = (("robin", "blue blue", "lake", "green!", "gold"),
          ("river", "white white", "moon", "silver;", "orange..."),
          ("cloud", "dark dark", "forest", "yellow...", "purple!"))
PROSE = (("The blue bicycle rolled down the", " hill"), ("A small bell rang at", " noon"),
         ("The kitchen window faced the", " garden"), ("Light rain fell on the", " roof"),
         ("Three paper boats crossed the", " pond"), ("Warm soup filled the", " bowl"))


def untouched(rt, text):
    """Fresh, unassisted lanes with four greedy emissions each. No labels or bank."""
    from endogen.relevance import parse
    qs = [parse("/query " + g[i] + " color", text).query for g in GROUPS for i in (0, 2)]
    if len(set(qs)) != 6:
        raise ValueError("Expected six distinct marked questions")
    cache = {q: [] for q in qs}
    for _ in range(4):
        logits = rt.native([(*q, *cache[q]) for q in qs])
        for q, y in zip(qs, logits.argmax(1).tolist(), strict=True):
            cache[q].append(y)
    return cache


def controls(rt, bank, gate, old, q, reply, captures):
    """At any divergence, each reader independently continues from its own winners."""
    import torch
    from endogen.reader import stop_signal
    # These residuals belong only to the current question and are dropped on return.
    current = {(*q, *reply["tokens"][:p]): h for p, (h, _, _) in enumerate(captures)}
    output, trace = {}, []
    for arm in ("raw", "B_gate"):
        out = []
        for p in range(4):
            r, end, conf, ok, _ = bank.read(q, p)
            if not ok or conf <= 0:
                break
            prefix = (*q, *out)
            if prefix not in current:
                current[prefix] = rt.residuals([prefix])
            h = current[prefix]
            if arm == "raw":
                delta, gain = old.apply(rt, h, r[None], torch.tensor([True]))
                logits = rt.head(h + delta)[0]
                stop = stop_signal(bank, q, p, ok, end) > 0
                trace.append((h, r[None], delta, float(gain[0]), logits, conf, end))
            else:
                logits = rt.head(legacy(gate, h, r[None]))[0]
                stop = end > 0
            out.append(int(logits.argmax()))
            if stop:
                break
        output[arm] = out
    return output, trace


def diagnose(rt, factor, reply, captures, controls_out, old_steps, target):
    """Offline numerical diagnostics on the common prefix only. Return scalars."""
    import torch
    from endogen.reader import basis, strength

    def describe(scores, y):
        competitor = scores.clone()
        competitor[y] = -torch.inf
        rival = int(competitor.argmax())
        return dict(winner=int(scores.argmax()), rival=rival, target_logit=float(scores[y]),
                    rival_logit=float(scores[rival]), margin=float(scores[y] - scores[rival]))

    rows = []
    for p, (a, b, y) in enumerate(zip(old_steps, captures, target)):
        if controls_out["raw"][:p] != reply["tokens"][:p]:
            break
        h, r, delta, gain, old_logits, confidence, signed = a
        h2, correction, fixed_logits = b
        if not torch.equal(h, h2):
            raise ValueError("Unmatched reset residual")
        base = rt.head(h)
        bank_logits = rt.head(r)
        w = bank_logits.softmax(1)
        z = basis(h, r, factor)
        norm = h.norm(dim=1, keepdim=True)
        scale = (h.square().mean(1, keepdim=True) + rt.base.config.eps).rsqrt()

        def axis(d):
            return torch.nn.functional.linear((d * norm) * scale * rt.base.output_norm, rt.head_weight)

        raw_axis, white_axis = axis(z[:, :, 1]), axis(z[:, :, 2])
        raw_t = float(strength(base, raw_axis, w)[0])
        white_t = float(strength(base, white_axis, w)[0])
        scores = base + gain*raw_axis
        centered = scores - (scores*w).sum(1, keepdim=True)
        gap = float(.5*(2*centered).logsumexp(1)[0])
        old, new = describe(old_logits, y), describe(fixed_logits, y)
        rival = old["rival"]
        # Difference against the *same* v0.1 competitor across all ray diagnostics.
        def contrast(x):
            return float(x[y] - x[rival])
        rows.append(dict(position=p, target=y, rival=rival, raw_bank_top=int(bank_logits[0].argmax()),
                         bank=describe(bank_logits[0], y), raw=old, repaired=new, base=describe(base[0], y),
                         base_margin=contrast(base[0]), axis_margin=contrast(raw_axis[0]),
                         raw_margin=contrast(old_logits), repaired_margin=contrast(fixed_logits),
                         raw_proposal=raw_t, white_proposal=white_t, old_gap=gap,
                         raw_gain=gain, repaired_gain=reply["steps"][p]["gain"],
                         raw_norm=float(delta.norm()), repaired_norm=float(correction.norm()),
                         member=True, confidence=confidence, raw_end=signed, stop=reply["steps"][p]["stop"]))
    return rows


def command(trace, group, app, line, expected):
    from endogen.cli import run
    sink = io.StringIO()
    rc = run(app, io.StringIO(line+"\n"), sink, machine=True)
    result = json.loads(sink.getvalue())
    record(trace, kind="command", group=group, command=line, result=result)
    if rc or result["status"] != expected:
        raise RuntimeError("Unexpected console operation")
    return result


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
    record(trace, kind="recall", group=group, case=case, command=line, query=q, target=target,
           decoded_target=decoded, roundtrip=decoded==" "+answer, predictions=out, reply=reply,
           diagnostics=diagnostics, donor_sha256=digest(donor), donor_norm=float(donor.norm()),
           raw_donor_sha256=digest(old_donor), raw_donor_norm=float(old_donor.norm()))
    return donor, old_donor


def prose(trace, group, j, app, donor, old_donor):
    from endogen.cli import dispatch
    from endogen.reader import digest
    from endogen.diagnostics import distortion
    rt, text = app.rt, app.text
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
    record(trace, kind="prose", group=group, case=j, prompt=prompt, target=y, reply=result,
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
            question(trace, g, "latest", app, gate, old, unassisted, key, revised)
            question(trace, g, "retained", app, gate, old, unassisted, other, second)
            command(trace, g, app, "/rollback", "rolled_back")
            if app.open_bank().dumps() != original:
                raise RuntimeError("Rollback mismatch")
            command(trace, g, app, "/query lamp color", "abstain")
            command(trace, g, app, f"/query {key} size", "abstain")
            command(trace, g, app, f"/query {GROUPS[g-1][2]} color", "abstain")
            for j, pair in enumerate(donors):
                prose(trace, g, j, app, *pair)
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
