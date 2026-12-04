"""NumPy-only v0.6 audit. Never starts a model or resumes a partial case."""
import argparse
import io
import json
import math
import os
from pathlib import Path
import sys
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
import numpy as np
from tools.lab03 import check, get_vector, verify_addition
from tools.ledger06 import require_complete
from tools.panel06 import schedule
from tools.precision04 import verify, ERRORS
from tools.replay05 import historical_files, ordinals, operation, git, sha, comparable, stages

CURRENT = ROOT / "evidence/v0.6.0"
PREVIOUS = "744fede62fe9ff63611f3fcd588eb62da4273bf3"
FREEZE = "21a891a2be45c8c6a877437de90d095f466eb8ba"
# Independent transcriptions of the tokenizer-only preflight. No live imports.
TARGET = ((("mint mint", [27415,27415]), ("amber!", [65326,0])),
          (("silver silver", [14527,14527]), ("peach...", [69638,1076])))
PROSE = (([760,73237,46028,279],15530), ([760,89343,8953,279],28443))
CHAT = [[248045,846,198,657,264,k,13,248046,198,248045,74455,198,248068,271,248069,271]
        for k in (13383,3098)]


def history():
    historical_files()
    check(git("rev-parse", FREEZE+"^").decode().strip() == PREVIOUS, "Wrong parent")
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    manifest = "evidence/v0.5.0/sha256.json"
    data = git("show", PREVIOUS+":"+manifest)
    check(data == (ROOT/manifest).read_bytes(), "Prior manifest changed")
    entries = json.loads(data)
    keys = "".join(PREVIOUS+":"+k+"\n" for k in entries)
    blobs = io.BytesIO(git("cat-file", "--batch", data=keys.encode()))
    for path, digest in entries.items():
        header = blobs.readline().split()
        check(header[1] == b"blob" and sha(blobs.read(int(header[2]))) == digest
              and blobs.read(1) == b"\n", "Prior source drift")
        if path.startswith(("tools/","evidence/","tests/","endogen/")) and path not in (
                "endogen/cli.py", "endogen/__init__.py"):
            check(sha((ROOT/path).read_bytes()) == digest, "Inherited implementation drift")
    check(not git("diff", "--name-only", FREEZE, "--", "endogen", ":!endogen/__init__.py",
                  "tools/panel06.py", "tools/smoke06.py", "tools/ledger06.py", "tools/monitor06.py",
                  "docs/PROTOCOL06.md", "docs/RECOVERY06.md", "evidence/bug2eval06"), "Freeze drift")


def resources(r, interim, rows):
    check(r["closed"] is True and r["exit_code"] == 0 and r["reason"] == "exit"
          and 0 < r["wall_seconds"] < r["limit_seconds"] == 600
          and r["cooperative_seconds"] == 590 and r["available_start_bytes"] >= r["preflight_bytes"] == 32*1024**3
          and 0 < r["peak_tree_rss_bytes"] <= r["limit_bytes"] == 48*1024**3
          and r["ac_start"] and r["ac_online"] and not r["anomalies"]
          and r["max_poll_gap_seconds"] <= 5 and r["max_clock_skew_seconds"] <= 2,
          "Resource gate failed")
    points = r["checkpoints"]
    check(len(points) > 1 and interim["checkpoints"] == points[:-1] and not interim["closed"]
          and interim["started_utc"] == r["started_utc"] and r["sampled_cpu_seconds"] > 0
          and all(p["ac_online"] and p["available_bytes"] > 0 for p in points)
          and points[-1]["wall_seconds"] == r["wall_seconds"], "Checkpoint drift")
    for items, fields in ((points, ("wall_seconds","sampled_cpu_seconds","peak_tree_rss_bytes")),
                          (rows, ("elapsed","cpu"))):
        for k in fields:
            values = [x[k] for x in items]
            check(all(math.isfinite(x) and x >= 0 for x in values) and values == sorted(values), "Clock drift")
    check(0 < rows[-1]["elapsed"] <= r["wall_seconds"] and rows[-1]["cpu"] > 0, "Worker clock")


def baseline(rows):
    check([x["kind"] for x in rows[:4]] == ["start","load","reset_check","banks"], "Initialization")
    ref = json.loads((ROOT/"evidence/v0.5.0/trace.jsonl").read_bytes().splitlines()[0])
    load = rows[1]
    check(load["frozen"] and all(load[k] == ref[k] for k in ("model","library","threads"))
          and load["template"] == "e84f32a23fdda27689f868aa4a1a5621f41133e51a48d7f3efcbea2839574259",
          "Asset drift")
    reset = rows[2]["result"]
    check(reset["status"] == "PASS" and reset["reference_frames_valid"] and reset["full_vocabulary_size"] == 248320
          and len(reset["history_comparisons"]) == 2 and reset["between_histories_max_logit_difference"] <= .001
          and all(x["trace_valid"] and x["same_unrestricted_winner"]
                  and max(x["max_logit_error"],x["attention_max_error"],x["convolution_max_error"]) <= .001
                  for x in reset["history_comparisons"]), "Reset failure")


def parity(control, reply, prefix, chat, vector):
    stages(reply, "chat" if chat else "complete", expression="untouched",
           stopping="completion_limit_or_end", fallback="ordinary")
    tokens = reply["tokens"]
    check(reply["status"] == "completion" and not reply["active"] and control["prefix"] == prefix
          and tokens == control["tokens"] and 0 < len(tokens) <= (2 if chat else 1)
          and (not chat or len(tokens) == 2 or tokens[-1] in (248044,248046))
          and not set(tokens[:-1]).intersection((248044,248046)), "Missing or mismatched completion")
    result = []
    for token, pair in zip(tokens, control["pairs"], strict=True):
        base, live = vector(pair["base"]), vector(pair["live"])
        err = float(np.max(np.abs(base-live)))
        check(err == pair["max_error"] <= .001 and token == int(base.argmax()) == int(live.argmax())
              and pair["applied"] == 0, "Ordinary forward mismatch")
        result.append((base, live))
    return result

def recount(folder=CURRENT):
    rows = list(map(json.loads, (folder/"trace.jsonl").read_bytes().splitlines()))
    r = json.loads((folder/"resource.json").read_bytes())
    interim = json.loads((folder/"resource.partial.json").read_bytes())
    cases = rows[4:-1]
    require_complete([f"{g}/{c}" for g,c,_ in schedule()], [row["case_id"] for row in cases],
                     bool(rows and rows[-1]["kind"] == "closed" and r["exit_code"] == 0))
    resources(r, interim, rows)
    baseline(rows)
    seen, donors, outcomes, scores, chats = set(), {}, [], [], []
    states = rows[3]["empty"].copy()
    check(len(states) == 2 and states[0] == states[1], "Different empty banks")

    def vector(key, size=248320):
        seen.add(key)
        return get_vector(folder, key, size)

    for row, (g, name, line) in zip(cases, schedule(), strict=True):
        reply = row["reply"]
        check(row["kind"] == "case" and row["line"] == line and row["before"] == states[g]
              and len(row["after"]) == 64 and 0 <= row["seconds"] <= r["wall_seconds"], "Case drift")
        change = name in ("teach", "replace", "forget")
        check((row["after"] != row["before"]) == change, "Unexpected mutation")
        states[g] = row["after"]
        if name in ("initial","latest"):
            value, ids = TARGET[g][int(name == "latest")]
            check(reply["status"] == "answer" and reply["active"], "Recall missing")
            diagnostic = ordinals(reply, ids)
            hits = reply["tokens"] == ids and reply["text"] == value
            stop = [x["stop"] for x in reply["steps"]] == [False,True]
            for i,(d,step) in enumerate(zip(row["donors"], reply["steps"], strict=True)):
                norm = float(np.linalg.norm(vector(d, 2048).astype(float)))
                check(norm > 0 and math.isclose(norm, step["displacement"], rel_tol=2e-6), "Donor mismatch")
                donors[g,name,i] = d
            outcomes.append(dict(group=g, case=name, exact=hits, stop=stop, ordinals=diagnostic,
                                 text=reply["text"], seconds=reply["seconds"]))
        elif name in ("prose", "chat"):
            chat = name == "chat"
            pairs = parity(row["control"], reply, CHAT[g] if chat else PROSE[g][0], chat, vector)
            if chat:
                # No gold chat continuation. Only score the distribution and parity.
                errors = []
                for base, live in pairs:
                    a, b = base.astype(float), live.astype(float)
                    a -= np.logaddexp.reduce(a)
                    b -= np.logaddexp.reduce(b)
                    errors.append(float(np.sum(np.exp(a)*(a-b))))
                chats.append(dict(group=g, tokens=reply["tokens"], kl=errors, text=reply["text"]))
                continue
            base, auto = pairs[0]
            y = PROSE[g][1]
            scores.append(dict(group=g, arm="automatic", **verify(base, auto, y)))
            h = vector(row["recipient"], 2048)
            for probe, (source, pos, arm) in zip(row["forced"], (
                    ("initial",0,"first"),("initial",1,"second"),("latest",1,"revised_second")), strict=True):
                d = donors[g,source,pos]
                check((probe["source"],probe["position"],probe["donor"]) == (source,pos,d)
                      and math.isclose(probe["norm"],probe["actual"],rel_tol=.001), "Forced exposure drift")
                verify_addition(folder, h, d, probe["norm"], probe["actual"])
                scores.append(dict(group=g, arm=arm, **verify(base, vector(probe["logits"]), y)))
        else:
            expected = dict(teach="taught",cross="abstain",absent="abstain",replace="replaced",
                            forget="forgotten",status="ok").get(name,"context_reset")
            check(reply["status"] == expected, "Wrong operation")
            operation(reply, expected, line)
            if expected != "abstain":
                n = int(name not in ("forget","reopen","status"))
                check((reply["facts"], reply["slots"]) == (n, 2*n), "Occupancy drift")
            if change or name == "status":
                check(reply["disk_bytes"] == (1031449 if name in ("teach","replace") else 515765),
                      "Disk size drift")
            if name == "status":
                check(reply["state_bytes"] == 515684 and reply["capacity"] == 61
                      and reply["quarantined"] == 0, "State drift")
    check({p.name for p in (folder/"vectors").iterdir()} == {k+".f32.gz" for k in seen}, "Vector inventory")
    check(len(scores)==8 and len(chats)==2 and len(outcomes)==4, "Missing observations")
    exact = sum(x["exact"] for x in outcomes)
    stops = sum(x["stop"] for x in outcomes)
    stats = {}
    for arm in ("automatic","first","second","revised_second"):
        group = [s for s in scores if s["arm"] == arm]
        check([s["group"] for s in group] == [0,1], "Wrong pairing")
        stats[arm] = {k: mean(x[k] for x in group) for k in ("before_nll","after_nll","excess","kl_pq","term")}
        stats[arm]["descriptive95"] = sorted(x["excess"] for x in group)
    precision = all(s["passed"] for s in scores)
    return dict(scientific="HOLD", contexts=2, eligible=bool(exact==stops==4 and precision),
                numerical=precision, exact=exact, stops=stops, abstentions=4, chat=chats,
                scores=scores, outcomes=outcomes, arms=stats,
                preserved_forced=all(stats[a]["descriptive95"][1] <= .25 for a in stats if a!="automatic"),
                maxima={k:max(x[k] for x in scores) for k in ERRORS},
                median_read_seconds=median(x["seconds"] for x in outcomes),
                worker_cpu_seconds=rows[-1]["cpu"], state_bytes=515684,
                resource={k:v for k,v in r.items() if k!="checkpoints"})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--history",action="store_true")
    p.add_argument("--source",type=Path,default=CURRENT)
    p.add_argument("--json",action="store_true")
    args = p.parse_args()
    if args.history:
        history()
    result = recount(args.source)
    if args.json:
        print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
    else:
        for k,digest in json.loads((CURRENT/"sha256.json").read_bytes()).items():
            f = (ROOT/k).resolve()
            check(f.is_relative_to(ROOT) and sha(f.read_bytes()) == digest,"Manifest drift "+k)
        check(comparable(json.loads(json.dumps(result)),json.loads((CURRENT/"summary.json").read_bytes())),
              "Summary drift")
        print("Engineering checks",result["eligible"],"| scientific HOLD | v0.3 and v0.5 HOLD")
        print("Exact",result["exact"],"stops",result["stops"],"abstentions",result["abstentions"])
        for name,x in result["arms"].items():
            print(name, "excess / KL", x["excess"],x["kl_pq"])
    return int(not result["eligible"])


if __name__ == "__main__":
    sys.exit(main())
