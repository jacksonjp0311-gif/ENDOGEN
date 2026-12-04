"""Offline verification of the bounded v0.7 study. No model, database or network."""
import argparse
import io
import json
import math
from pathlib import Path
from statistics import mean, median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import bounds07, precision04
from tools.lab03 import check, get_vector, verify_addition
from tools.ledger06 import require_complete
from tools.panel07 import schedule
from tools.replay05 import historical_files, ordinals, operation, git, sha, comparable, stages
from tools.replay06 import resources, baseline
import numpy as np

CURRENT = ROOT/"evidence/v0.7.0"
PREVIOUS = "3a40e61c663a7c4a624aa5cd594e4969bda869d5"
FREEZE = "6a166ea5da6c0dc168863ee58281a7560a0abf2e"
# Transcribed from the header-only preflight, separate from all inference code.
TARGET = ((("gold gold", [6414,6414]), ("violet!", [76990,0])),
          (("blue blue", [6105,6105]), ("orange...", [18016,1076])))
PROSE = (([7691,41514,14799,1083,279],10212), ([1465,8660,279,2235],2236))
BODY = {"related": ([3710,1829,369,15879,30,3648,3299,13], [623,799,3299,11,1092,1829,369,11456,30]),
        "unrelated": ([657,799,2182,13], [33963,799,45022,13])}


def history():
    historical_files()
    check(git("rev-parse", FREEZE+"^").decode().strip() == PREVIOUS, "Wrong parent")
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    for tag, pin in (("v0.5.0","744fede62fe9ff63611f3fcd588eb62da4273bf3"),("v0.6.0",PREVIOUS)):
        manifest = f"evidence/{tag}/sha256.json"
        data = git("show", pin+":"+manifest)
        check(data == (ROOT/manifest).read_bytes(), "Prior manifest changed")
        entries = json.loads(data)
        keys = "".join(pin+":"+k+"\n" for k in entries)
        blobs = io.BytesIO(git("cat-file","--batch",data=keys.encode()))
        for path, digest in entries.items():
            header = blobs.readline().split()
            check(header[1] == b"blob" and sha(blobs.read(int(header[2]))) == digest
                  and blobs.read(1) == b"\n", "Prior source drift")
            if path.startswith("evidence/") or (pin == PREVIOUS and path.startswith(
                    ("tools/","tests/","endogen/")) and path not in ("endogen/cli.py","endogen/__init__.py")):
                check(sha((ROOT/path).read_bytes()) == digest, "Inherited implementation drift")
    check(not git("diff","--name-only",FREEZE,"--","endogen",":!endogen/__init__.py",
                  "tools/panel07.py","tools/smoke07.py","tools/bounds07.py","docs/PROTOCOL07.md",
                  "tools/bug2eval07.py","evidence/bug2eval07"), "Frozen implementation changed")


def verify(z, changed, y=None):
    result = bounds07.verify(z, changed, y)
    # A harmless fixed index allows the independent legacy KL calculation on
    # unlabeled chat. No loss at that index is kept or interpreted.
    reference = precision04.verify(z, changed, 0 if y is None else y)
    keys = ("kl_pq",) if y is None else ("before_nll","after_nll","excess","kl_pq","term")
    result["drift"] = max(abs(result[k]-reference[k]) for k in keys)
    result["passed"] = bool(result["passed"] and reference["passed"] and result["drift"] <= 1e-10)
    return result


def parity(control, reply, prefix, chat, vector):
    stages(reply, "chat" if chat else "complete", expression="untouched",
           stopping="completion_limit_or_end", fallback="ordinary")
    tokens = reply["tokens"]
    check(reply["status"] == "completion" and not reply["active"] and control["prefix"] == prefix
          and tokens == control["tokens"] and 0 < len(tokens) <= (16 if chat else 1)
          and control["text"] == reply["text"] and not set(tokens[:-1]).intersection((248044,248046)),
          "Missing or mismatched completion")
    ended = tokens[-1] in (248044,248046)
    check(control["stop"] == ("end" if ended else "limit")
          and (ended or len(tokens) == (16 if chat else 1)), "Invalid stopping boundary")
    check(control["inputs"] == [prefix+tokens[:i] for i in range(len(tokens))], "Live prefix drift")
    result = []
    for token, pair in zip(tokens, control["pairs"], strict=True):
        base, live = vector(pair["base"]), vector(pair["live"])
        err = float(np.max(np.abs(base-live)))
        check(err == pair["max_error"] <= .001 and token == int(base.argmax()) == int(live.argmax())
              and pair["applied"] == 0, "Ordinary forward mismatch")
        result.append((base, live))
    return result


def fixed():
    """Recheck the historical genuine first-position forced donors without new forwards."""
    folder = ROOT/"evidence/v0.3.0"
    rows = []
    for r in map(json.loads,(folder/"trace.jsonl").read_bytes().splitlines()):
        if r["kind"] != "prose":
            continue
        v = r["vectors"]
        check(v["donor"] == r["donor_sha256"] and r["donor_norm"] > 0, "Missing fixed donor")
        d = get_vector(folder, v["donor"], 2048)
        check(math.isclose(float(np.linalg.norm(d.astype(float))),r["donor_norm"],rel_tol=2e-6), "Norm drift")
        verify_addition(folder, get_vector(folder,v["recipient"],2048), v["donor"], r["donor_norm"], r["actual_norm"])
        pair = [get_vector(folder,v[k],248320) for k in ("base","forced")]
        s = verify(*pair, r["target"])
        check(s["passed"] and abs(s["excess"]-r["forced"]["excess"]) <= 1e-9, "Historical score drift")
        rows.append(dict(group=r["group"], case=r["case"], **s))
    require_complete([(g,j) for g in range(3) for j in range(2)], [(x["group"],x["case"]) for x in rows], True)
    means = [mean(x["excess"] for x in rows if x["group"]==g) for g in range(3)]
    return dict(rows=rows, context_means=means, excess=mean(means), kl=mean(s["kl_pq"] for s in rows),
                ceiling=.25, upper=max(means), passed=max(means)<=.25)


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
        elif name in ("ambiguous","incomplete"):
            stages(reply, name)
            check(reply["status"] == "error" and not reply.get("tokens")
                  and ("/query" if name=="ambiguous" else "/revise") in reply["reason"],
                  "Missing clarification")
        elif name in ("prose","related","unrelated"):
            chat = name in BODY
            prefix = ([248045,846,198,*BODY[name][g],248046,198,248045,74455,198,248068,271,248069,271]
                      if chat else PROSE[g][0])
            pairs = parity(row["control"], reply, prefix, chat, vector)
            if chat:
                chats.append(dict(group=g, case=name, tokens=reply["tokens"], text=reply["text"],
                                  stop=row["control"]["stop"], steps=[verify(a,b) for a,b in pairs]))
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
    check(len(scores)==8 and len(chats)==4 and len(outcomes)==4, "Missing observations")
    exact = sum(x["exact"] for x in outcomes)
    stops = sum(x["stop"] for x in outcomes)
    stats = {}
    for arm in ("automatic","first","second","revised_second"):
        group = [s for s in scores if s["arm"] == arm]
        check([s["group"] for s in group] == [0,1], "Wrong pairing")
        stats[arm] = {k: mean(x[k] for x in group) for k in ("before_nll","after_nll","excess","kl_pq","term")}
        stats[arm]["descriptive95"] = sorted(x["excess"] for x in group)
    all_pairs = scores + [s for c in chats for s in c["steps"]]
    historical = fixed()
    prior = bounds07.archive()
    precision = prior["passed"] and all(s["passed"] for s in all_pairs)
    bank = [o for out in outcomes for o in out["ordinals"]]
    diagnostic_hits = sum(o["bank_top"] == o["target"] for o in bank)
    return dict(scientific="HOLD", contexts=2, eligible=bool(exact==stops==4 and precision),
                numerical=precision, exact=exact, stops=stops, abstentions=4, chat=chats,
                scores=scores, outcomes=outcomes, arms=stats, historical=historical, previous=prior,
                accepted_reads=len(outcomes), bank_hits=diagnostic_hits, emitted=len(bank),
                native_hits=sum(o["native_top"] == o["target"] for o in bank),
                clarifications=4, unrelated_prose=2, chat_steps=len(all_pairs)-len(scores),
                preserved_forced=all(stats[a]["descriptive95"][1] <= .25 for a in stats if a!="automatic"),
                maxima={k:max(x[k] for x in all_pairs) for k in (*bounds07.ERRORS,"drift")},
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
