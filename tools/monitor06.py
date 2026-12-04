"""One local worker. Checkpoint resource observations independently of inference."""
from datetime import datetime, timezone
import json
import os
import subprocess
import time


LIMIT = 600
COOPERATIVE = 590
MEMORY = 48 * 1024**3
PREFLIGHT = 32 * 1024**3
INTERVAL = 2.0
POLL = 0.2


def _utc(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat(timespec="milliseconds")


def _write(path, receipt):
    # Leave the last complete checkpoint readable if power is lost mid-write.
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf8", newline="\n") as file:
        json.dump(receipt, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")
        file.flush()
        os.fsync(file.fileno())
    os.replace(tmp, path)


def _host(ps):
    battery = ps.sensors_battery()
    ac = None if battery is None else battery.power_plugged
    return ac, ps.virtual_memory().available


def _tree(ps, worker, cpu):
    """Aggregate visible descendants, including the Windows venv redirector.

    Retain observed CPU counts across descendant exit. PIDs are never serialized.
    """
    try:
        members = [worker, *worker.children(recursive=True)]
    except ps.NoSuchProcess:
        members = [worker]
    rss = 0
    for member in members:
        try:
            with member.oneshot():
                key = (member.pid, member.create_time())
                rss += member.memory_info().rss
                tick = member.cpu_times()
                cpu[key] = max(cpu.get(key, 0), tick.user + tick.system)
        except ps.NoSuchProcess:
            continue
    return rss


def _stop(ps, proc, worker):
    # The only root considered here is our Popen handle. Never find by name.
    if proc.poll() is None:
        try:
            children = worker.children(recursive=True) if worker is not None else []
        except ps.NoSuchProcess:
            children = []
        for child in reversed(children):
            try:
                child.kill()
            except ps.NoSuchProcess:
                pass
        if proc.poll() is None:
            proc.kill()
    return proc.wait()


def _elapsed(r, start, epoch, now, wall):
    mono, clock = now - start, wall - epoch
    gap = max(mono - r["monotonic_seconds"], clock - r["clock_seconds"])
    skew = abs(mono - clock)
    r.update(monotonic_seconds=mono, clock_seconds=clock, observed_utc=_utc(wall),
             wall_seconds=max(r["wall_seconds"], mono, clock),
             max_poll_gap_seconds=max(r["max_poll_gap_seconds"], gap),
             max_clock_skew_seconds=max(r["max_clock_skew_seconds"], skew))
    for condition, name in ((gap > 5, "poll_gap"), (skew > 2, "clock_divergence")):
        if condition and name not in r["anomalies"]:
            r["anomalies"].append(name)


def _checkpoint(r, path):
    fields = ("wall_seconds", "monotonic_seconds", "clock_seconds", "sampled_cpu_seconds",
              "peak_tree_rss_bytes", "ac_online", "available_bytes")
    r["checkpoints"].append({k: r[k] for k in fields})
    _write(path, r)


def _limit(r):
    if r["ac_online"] is not True:
        return "ac_unavailable"
    if r["wall_seconds"] >= LIMIT:
        return "time_limit"
    if r["peak_tree_rss_bytes"] > MEMORY:
        return "memory_limit"
    return None


def supervise(command, out, env):
    """Use a new directory. Return zero only for a clean, within-budget exit.

    The supervisor and worker share Windows' monotonic clock. A wall-clock jump
    forward can shorten the budget. A backwards adjustment cannot extend it.
    Sampled process CPU is a lower bound even after a clean worker exit.
    """
    import psutil as ps

    partial = out / "resource.partial.json"
    final = out / "resource.json"
    if final.exists() or partial.exists() or (out / "trace.jsonl").exists():
        raise FileExistsError("Refusing to overwrite an existing campaign")
    partial.touch(exist_ok=False)
    start, epoch = time.monotonic(), time.time()
    r = dict(kind="supervisor", reason="starting", exit_code=None, closed=False,
             wall_seconds=0.0, monotonic_seconds=0.0, clock_seconds=0.0,
             started_utc=_utc(epoch), observed_utc=_utc(epoch), limit_seconds=LIMIT,
             cooperative_seconds=COOPERATIVE, limit_bytes=MEMORY, preflight_bytes=PREFLIGHT,
             peak_tree_rss_bytes=0, sampled_cpu_seconds=0.0, available_start_bytes=None,
             available_bytes=None, min_available_bytes=None, ac_start=None, ac_online=None,
             samples=0, max_poll_gap_seconds=0.0, max_clock_skew_seconds=0.0,
             anomalies=[], checkpoints=[])
    proc = worker = None
    cpu = {}
    try:
        ac, available = _host(ps)
        r.update(ac_start=ac, ac_online=ac, available_start_bytes=available,
                 available_bytes=available, min_available_bytes=available)
        _elapsed(r, start, epoch, time.monotonic(), time.time())
        r["reason"] = _limit(r) or ("ram_preflight" if available < PREFLIGHT else "running")
        _checkpoint(r, partial)
        if r["reason"] != "running":
            return 1
        child_env = dict(env, ENDOGEN_START_MONOTONIC=str(start),
                         ENDOGEN_DEADLINE_MONOTONIC=str(start + COOPERATIVE))
        proc = subprocess.Popen(command, env=child_env)
        next_save = INTERVAL
        while True:
            ac, available = _host(ps)
            if worker is None:
                try:
                    worker = ps.Process(proc.pid)
                except ps.NoSuchProcess:
                    if proc.poll() is None:
                        raise
            rss = _tree(ps, worker, cpu) if worker is not None else 0
            r.update(ac_online=ac, available_bytes=available,
                     min_available_bytes=min(r["min_available_bytes"], available),
                     peak_tree_rss_bytes=max(r["peak_tree_rss_bytes"], rss),
                     sampled_cpu_seconds=sum(cpu.values()), samples=r["samples"] + 1)
            _elapsed(r, start, epoch, time.monotonic(), time.time())
            stop = _limit(r)
            if stop or proc.poll() is not None:
                r["reason"] = stop or "exit"
                break
            if r["wall_seconds"] >= next_save:
                _checkpoint(r, partial)
                next_save = r["wall_seconds"] + INTERVAL
            time.sleep(min(POLL, LIMIT - r["wall_seconds"]))
    except BaseException as exc:
        r.update(reason="monitor_error", error_type=type(exc).__name__)
        raise
    finally:
        if proc is not None:
            r["exit_code"] = _stop(ps, proc, worker)
        _elapsed(r, start, epoch, time.monotonic(), time.time())
        if r["reason"] == "exit":
            r["reason"] = _limit(r) or "exit"
        r["closed"] = True
        _checkpoint(r, final)
    return int(r["reason"] != "exit" or r["exit_code"] != 0)
