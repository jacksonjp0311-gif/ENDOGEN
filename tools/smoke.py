"""Single local CPU smoke with a hard ten-minute outer deadline. Run from repository root."""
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
LIMIT = 600
GATE_HASH = "efc1599c0ad6e023547aebbfc2d8653c8a80d46ca90f20777fbfd047a543ef8c"
GROUPS = (("robin", "blue blue", "lake", "green!", "gold"),
          ("bird", "red red", "tree", "pink!", "black"))
PROSE = (("A neat stack of clean", " plates"), ("The wooden bench was", " painted"),
         ("Fresh bread smells", " good"), ("A clock hangs above the", " door"))


def record(path, **row):
    with path.open("a", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=True, allow_nan=False) + "\n")
    print(row["kind"], row.get("case", ""), flush=True)


def legacy(gate, h, r):
    # Historical B_gate, using the verified checkpoint solely in this comparator.
    import math
    value_norm = math.sqrt(2048)
    radius = 4. * h.norm(dim=1, keepdim=True)
    alpha = radius / r.norm(dim=1, keepdim=True).clamp_min(value_norm)
    log_tau, suppression = gate.unbind()
    fourth = (r.norm(dim=1, keepdim=True) / value_norm).pow(4)
    confidence = fourth / (fourth + (4 * log_tau).exp())
    attenuation = confidence * suppression.sigmoid()
    alpha = alpha * confidence
    displacement = alpha * r - attenuation * h
    clip = (radius / displacement.norm(dim=1, keepdim=True).clamp_min(1e-12)).clamp(max=1.)
    return (1. - attenuation * clip) * h + (alpha * clip) * r


def controls(rt, memory, gate, q, current, baseline):
    """Use a cached residual only for the identical *current* prefix in this question."""
    from endogen.reader import stop_signal
    traces = {}
    for arm in ("B_gate", "B_gate_structural", "untouched"):
        if arm == "untouched" and q in baseline:
            traces[arm] = baseline[q]
            continue
        out = []
        for p in range(4):
            prefix = (*q, *out)
            if prefix not in current:
                current[prefix] = rt.residuals([prefix])
            h = current[prefix]
            if arm != "untouched":
                raw, end, conf, ok, _ = memory.read(q,p)
                if not ok or conf <= 0:
                    break
                h = legacy(gate, h, raw[None])
            out.append(int(rt.head(h)[0].argmax()))
            if arm == "B_gate" and end > 0:
                break
            if arm == "B_gate_structural" and stop_signal(memory,q,p,True,end)>0:
                break
        traces[arm] = out
        if arm == "untouched":
            baseline[q] = out
    return traces


def execute(args):
    start = time.monotonic()
    import torch
    from endogen.backbone import FrozenQwen
    from endogen.text import Text
    from endogen.engine import Session
    from endogen.cli import dispatch, run
    from endogen.reader import RawReader, digest
    from endogen.relevance import parse
    from endogen.diagnostics import distortion

    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    if hashlib.sha256(args.gate.read_bytes()).hexdigest() != GATE_HASH:
        raise ValueError("Use the original B_gate seed 201")
    gate = torch.load(args.gate,map_location="cpu",weights_only=True)["state"]["gate"]
    trace = args.out / "trace.jsonl"
    with torch.no_grad(), tempfile.TemporaryDirectory() as tmp, FrozenQwen(
            args.model,args.ggml_lib,8,deadline=start+LIMIT-10) as rt:
        text = Text(rt.base.store.meta)
        reader = RawReader(rt)
        record(trace, kind="load", seconds=time.monotonic()-start, model=rt.model_sha256,
               library=rt.library_sha256, gate=GATE_HASH, metric=digest(reader.factor),
               torch=str(torch.__version__), python=sys.version.split()[0], threads=torch.get_num_threads(),
               frozen=not any(p.requires_grad for p in rt.base.parameters()))
        reset = rt.verify_reset(text.encode("A light breeze"),text.encode("The quiet hills"),
                                parse("/query robin color",text).query)
        record(trace,kind="reset",**reset)
        if reset["status"]!="PASS":
            raise ValueError("Failed reset")
        for group,(key, first, other, second, revised) in enumerate(GROUPS):
            baseline = {}
            def open_stream():
                return Session(rt,text,Path(tmp),f"panel-{group}",tokens=1,reader=reader)
            app = open_stream()
            def issue(line, expected):
                stream = io.StringIO()
                rc = run(app, io.StringIO(line+"\n"),stream,machine=True)
                r = json.loads(stream.getvalue())
                record(trace,kind="command",group=group,command=line,result=r)
                if rc or r["status"] != expected:
                    raise RuntimeError("Unexpected console result")
                return r

            def question(case, name, answer):
                line = "/query "+name+" color"
                snapshots = []
                reply = dispatch(app,line,lambda p,h,d,z: snapshots.append((h,d,z)))
                if reply["status"]!="answer":
                    record(trace,kind="failed_query",group=group,case=case,result=reply)
                    raise ValueError("No answer")
                q = parse(line,text).query
                current = {(*q,*reply["tokens"][:p]):s[0] for p,s in enumerate(snapshots)}
                predictions = controls(rt,app.open_bank(),gate,q,current,baseline)
                # Offline scoring starts only after free generation on all arms.
                target = text.encode(" "+answer)
                predictions["raw"] = reply["tokens"]
                record(trace,kind="recall",group=group,case=case,command=line,query=q,target=target,
                       predictions=predictions,reply=reply,donor_sha256=digest(snapshots[0][1]),
                       donor_norm=float(snapshots[0][1].norm()))
                return snapshots[0][1]

            issue("/teach "+key+" color "+first,"taught")
            issue("/teach "+other+" color "+second,"taught")
            issue("/reset","context_reset")
            app = open_stream()
            issue("/status","ok")
            donors = [question("initial",key,first),question("other",other,second)]
            original = app.open_bank().dumps()
            issue("/replace "+key+" color "+revised,"replaced")
            issue("/reset","context_reset")
            app = open_stream()
            question("latest",key,revised)
            question("retained",other,second)
            issue("/rollback","rolled_back")
            if app.open_bank().dumps() != original:
                raise RuntimeError("Rollback mismatch")
            issue("/query lamp color","abstain")
            issue("/query "+key+" size","abstain")
            issue("/query "+("bird" if group==0 else "robin")+" color","abstain")
            for j,donor in enumerate(donors):
                prompt, suffix = PROSE[group*2+j]
                captures = []
                result = dispatch(app,prompt,lambda p,h,d,z: captures.append((h,d,z)))
                h,_,auto = captures[0]
                # Independent ordinary path with exactly the same current text.
                base = rt.native([text.encode(prompt)])[0]
                forced = rt.head(h+donor)[0]
                target = text.encode(suffix)
                if len(target)!=1 or text.encode(prompt+suffix)!=text.encode(prompt)+target:
                    raise ValueError("Prose boundary")
                record(trace,kind="prose",group=group,case=j,prompt=prompt,target=target[0],
                       reply=result,base_top=int(base.argmax()),forced_top=int(forced.argmax()),
                       automatic=distortion(base,auto,target[0]),forced=distortion(base,forced,target[0],32),
                       max_auto_error=float((base-auto).abs().max()),donor_sha256=digest(donor),
                       donor_norm=float(donor.norm()),actual_norm=float(((h+donor)-h).norm()))
            issue("/forget "+key+" color","forgotten")
            issue("/query "+key+" color","abstain")
            issue("/status","ok")
        record(trace,kind="closed",cpu_seconds=time.process_time(),wall_seconds=time.monotonic()-start)


def tree_rss(handle):
    """Include a Windows venv redirector and its real worker in the sample."""
    import psutil
    total = 0
    for member in [handle, *handle.children(recursive=True)]:
        try:
            total += member.memory_info().rss
        except psutil.NoSuchProcess:
            continue
    return total


def monitor(proc, start, seconds, memory):
    import psutil
    peak, reason = 0, "exit"
    try:
        handle = psutil.Process(proc.pid)
        while proc.poll() is None:
            peak = max(peak,tree_rss(handle))
            if time.monotonic()-start >= seconds or peak > memory:
                reason = "resource_limit"
                break
            time.sleep(.2)
    except psutil.NoSuchProcess:
        pass
    finally:
        if proc.poll() is None:
            # Terminate only this supervisor's own child tree on limit or interruption.
            try:
                descendants = psutil.Process(proc.pid).children(recursive=True)
            except psutil.NoSuchProcess:
                descendants = []
            for child in reversed(descendants):
                try:
                    child.kill()
                except psutil.NoSuchProcess:
                    pass
            proc.kill()
        code = proc.wait()
    return dict(reason=reason,exit_code=code,wall_seconds=time.monotonic()-start,
                peak_tree_rss_bytes=peak,limit_seconds=seconds,limit_bytes=memory)


def supervise(args):
    import psutil
    args.out.mkdir(parents=True,exist_ok=False)
    start = time.monotonic()
    proc = subprocess.Popen([str(args.python),"-B",str(Path(__file__).resolve()),*sys.argv[1:],"--worker"],
                            env=dict(os.environ,OMP_NUM_THREADS="8",MKL_NUM_THREADS="8"))
    receipt = monitor(proc,start,LIMIT,48*1024**3)
    record(args.out/"resource.json",kind="supervisor",**receipt)
    return int(receipt["exit_code"]!=0 or receipt["reason"]!="exit")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("model","ggml-lib","gate","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--python",type=Path,default=sys.executable,help="Offline PyTorch worker Python")
    parser.add_argument("--worker",action="store_true",help=argparse.SUPPRESS)
    opts=parser.parse_args()
    if opts.worker:
        execute(opts)
    else:
        sys.exit(supervise(opts))
