"""Offline verification of the bounded v0.8 study. No model, database or network."""
import argparse
import io
import json
import math
from pathlib import Path
from statistics import mean, median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import bounds07
from tools.lab03 import check, get_vector, verify_addition
from tools.ledger06 import require_complete
from tools.panel08 import schedule
from tools.replay07 import fixed, verify
from tools.replay05 import FIRST, REFERENCE, HOLD, BASE, ordinals, operation, git, sha, comparable, stages
from tools.replay06 import resources, baseline
import numpy as np

CURRENT = ROOT/"evidence/v0.8.0"
PREVIOUS = "a341783c9cd7861392b99d2a415a4d1c4279d2c7"
FREEZE = "57196747d8792899746b2f628a3bfd7574063efc"
# Transcribed from the header-only preflight, separate from all inference code.
TARGET = ((("green tea", [5983,14799]), ("lemon tea", [28503,14799])),
          (("red red", [2438,2438]), ("purple!", [24142,0])))
QUERY = ([6171,6714,2002,6808,869], [6171,12515,2002,1829,869])
PROSE = (([760,5388,59736,279],4776), ([760,21208,772,2919,290,279],18698))
BODY = {"related": ([657,264,3882,6808,13,3648,3299,13], [3710,1829,369,279,59024,12515,30,3648,3299,13]),
        "unrelated": ([657,799,17264,13736,13], [657,799,11247,13])}


def history():
    """Verify every original tree, all retained receipts and v0.7 runtime dependencies."""
    check(git("rev-parse", FREEZE+"^").decode().strip() == PREVIOUS, "Wrong parent")
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    for tag, pin in (("",FIRST),("v0.2.0",REFERENCE),("v0.3.0",HOLD),("v0.4.0",BASE),
                     ("v0.5.0","744fede62fe9ff63611f3fcd588eb62da4273bf3"),
                     ("v0.6.0","3a40e61c663a7c4a624aa5cd594e4969bda869d5"), ("v0.7.0",PREVIOUS)):
        manifest = f"evidence/{tag}/sha256.json" if tag else "evidence/sha256.json"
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
                    ("tools/","tests/","endogen/")) and path not in ("endogen/__main__.py","endogen/__init__.py")):
                check(sha((ROOT/path).read_bytes()) == digest, "Inherited implementation drift")
    check(not git("diff","--name-only",FREEZE,"--","endogen",":!endogen/__init__.py",
                  "tools/panel08.py","tools/smoke08.py","docs/PROTOCOL08.md",
                  "tools/bug2eval08.py","evidence/bug2eval08"), "Frozen implementation changed")


def check_route(row, name):
    reply = row["reply"]
    source = ("remembered_assertion" if name in ("initial","latest") else
              "frozen_model" if name in ("related","unrelated","prose") else None)
    check(reply.get("source") == source, "Wrong provenance")
    n = len(reply.get("tokens", []))
    check((n > 0) == bool(source) and row["observations"] == n, "Unexpected expression")
    check(row["forwards"] == n, "Unexpected forward")


def check_prefix(group, read, generated, i):
    check(read["prefix"] == QUERY[group]+generated[:i], "Unexpected recall prefix")


def parity(control, reply, prefix, chat, vector):
    stages(reply, "chat" if chat else "complete", expression="untouched",
           stopping="completion_limit_or_end", fallback="ordinary")
    tokens = reply["tokens"]
    check(reply["status"] == "completion" and not reply["active"] and control["prefix"] == prefix
          and tokens == control["tokens"] and 0 < len(tokens) <= (4 if chat else 1)
          and control["text"] == reply["text"] and not set(tokens[:-1]).intersection((248044,248046)),
          "Missing or mismatched completion")
    ended = tokens[-1] in (248044,248046)
    check(control["stop"] == ("end" if ended else "limit")
          and (ended or len(tokens) == (4 if chat else 1)), "Invalid stopping boundary")
    check(control["inputs"] == [prefix+tokens[:i] for i in range(len(tokens))], "Live prefix drift")
    result = []
    for token, pair in zip(tokens, control["pairs"], strict=True):
        base, live = vector(pair["base"]), vector(pair["live"])
        err = float(np.max(np.abs(base-live)))
        check(err == pair["max_error"] <= .001 and token == int(base.argmax()) == int(live.argmax())
              and pair["applied"] == 0, "Ordinary forward mismatch")
        result.append((base, live))
    return result


def paired(values):
    """Each stream gets equal weight. Enumerate the four ordered two-stream draws."""
    a, b = values
    draws = sorted((x+y)/2 for x in (a,b) for y in (a,b))
    return dict(contexts=[a,b], mean=mean(values), descriptive95=[draws[0],draws[-1]])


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
    authorized = []
    states = rows[3]["empty"].copy()
    check(len(states) == 2 and states[0] == states[1], "Different empty banks")

    def vector(key, size=248320):
        seen.add(key)
        return get_vector(folder, key, size)

    for row, (g, name, line) in zip(cases, schedule(), strict=True):
        reply = row["reply"]
        check(row["kind"] == "case" and row["line"] == line and row["before"] == states[g]
              and len(row["after"]) == 64 and 0 <= row["seconds"] <= r["wall_seconds"], "Case drift")
        check_route(row, name)
        change = name in ("teach", "replace", "forget")
        check((row["after"] != row["before"]) == change, "Unexpected mutation")
        states[g] = row["after"]
        if name == "forget":
            check(states[g] == rows[3]["empty"][g], "Deletion left numerical state")
        if name in ("initial","latest"):
            value, ids = TARGET[g][int(name == "latest")]
            check(reply["status"] == "answer" and reply["active"], "Recall missing")
            diagnostic = ordinals(reply, ids)
            hits = reply["tokens"] == ids and reply["text"] == value
            stop = [x["stop"] for x in reply["steps"]] == [False,True]
            for i,(read,step) in enumerate(zip(row["reads"], reply["steps"], strict=True)):
                d = read["donor"]
                check_prefix(g, read, reply["tokens"], i)
                norm = float(np.linalg.norm(vector(d, 2048).astype(float)))
                check(norm > 0 and math.isclose(norm, step["displacement"], rel_tol=2e-6)
                      and read["norm"] == step["displacement"], "Donor mismatch")
                verify_addition(folder, vector(read["recipient"], 2048), d, read["norm"], read["actual"])
                donors[g,name,i] = d
                z = vector(read["logits"])
                check(int(z.argmax()) == reply["tokens"][i], "Incorrect reported native winner")
                y = ids[i] if i < len(ids) else None
                authorized.append(dict(group=g, case=name, position=i, target=y,
                                       **verify(vector(read["base"]), z, y)))
            outcomes.append(dict(group=g, case=name, exact=hits, stop=stop, ordinals=diagnostic,
                                 text=reply["text"], seconds=reply["seconds"]))
        elif name in ("default", "enable", "check", "new_session", "reenable", "disable"):
            stages(reply, "scope")
            check(reply["status"] == "scope" and reply["enabled"] is (name in ("enable","check","reenable")),
                  "Opt-in drift")
        elif name == "conflict":
            stages(reply, "teach", "matched", "rejected")
            check(reply["status"] == "rejected" and reply["reason"] == "exists", "Duplicate admitted")
        elif name == "ambiguous":
            stages(reply, "ambiguous")
            check(reply["status"] == "error" and "Name one" in reply["reason"], "Missing clarification")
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
            wrong = row["simulated"]
            d = donors[1-g,"latest",0]
            check((wrong["group"],wrong["source"],wrong["position"],wrong["donor"]) == (1-g,"latest",0,d)
                  and math.isclose(wrong["norm"], wrong["actual"], rel_tol=.001), "Simulated donor drift")
            verify_addition(folder, h, d, wrong["norm"], wrong["actual"])
            scores.append(dict(group=g, arm="simulated", **verify(base, vector(wrong["logits"]), y)))
        else:
            expected = dict(teach="taught",cross="abstain",absent="abstain",replace="replaced",
                            forget="forgotten",status="ok").get(name,"context_reset")
            check(reply["status"] == expected, "Wrong operation")
            operation(reply, expected, line)
            if expected != "abstain":
                n = int(name not in ("forget","reload","status"))
                check((reply["facts"], reply["slots"]) == (n, 2*n), "Occupancy drift")
            if change or name == "status":
                check(reply["disk_bytes"] == (1031449 if name in ("teach","replace") else 515765),
                      "Disk size drift")
            if name == "status":
                check(reply["state_bytes"] == 515684 and reply["capacity"] == 61
                      and reply["quarantined"] == 0, "State drift")
    check({p.name for p in (folder/"vectors").iterdir()} == {k+".f32.gz" for k in seen}, "Vector inventory")
    check(len(scores)==10 and len(chats)==4 and len(outcomes)==4, "Missing observations")
    exact = sum(x["exact"] for x in outcomes)
    stops = sum(x["stop"] for x in outcomes)
    stats = {}
    for arm in ("automatic","simulated","first","second","revised_second"):
        group = [s for s in scores if s["arm"] == arm]
        check([s["group"] for s in group] == [0,1], "Wrong pairing")
        stats[arm] = {k: mean(x[k] for x in group) for k in ("before_nll","after_nll","excess","kl_pq","term")}
        stats[arm]["excess_by_recipient"] = [x["excess"] for x in group]
        if arm != "simulated":
            stats[arm]["descriptive95"] = paired(stats[arm]["excess_by_recipient"])["descriptive95"]
    all_pairs = scores + [s for c in chats for s in c["steps"]]
    impact = {k: paired([mean(x[k] for x in authorized if x["group"] == g and x[k] is not None)
                         for g in (0,1)]) for k in ("before_nll","after_nll","excess","kl_pq","range")}
    historical = fixed()
    prior = bounds07.archive()
    precision = prior["passed"] and all(s["passed"] for s in all_pairs+authorized)
    bank = [o for out in outcomes for o in out["ordinals"]]
    diagnostic_hits = sum(o["bank_top"] == o["target"] for o in bank)
    return dict(scientific="HOLD", contexts=2, eligible=bool(exact==stops==4 and precision),
                numerical=precision, exact=exact, stops=stops, abstentions=4, chat=chats,
                scores=scores, outcomes=outcomes, arms=stats, historical=historical, previous=prior,
                accepted_reads=len(outcomes), bank_hits=diagnostic_hits, emitted=len(bank),
                native_hits=sum(o["native_top"] == o["target"] for o in bank),
                clarifications=2, conflicts=2, corrections=2, deletions=2, false_activations=0,
                authorized=authorized, recall_impact=impact,
                exact_by_context=paired([mean(x["exact"] for x in outcomes if x["group"]==g) for g in (0,1)]),
                median_turn_seconds={c:median(x["reply"]["seconds"] for x in cases if x["case_id"].endswith("/"+c))
                                     for c in ("teach","replace","initial","latest","forget","related","unrelated")},
                unrelated_prose=2, chat_steps=len(all_pairs)-len(scores),
                fresh_forced_passed=all(stats[a]["descriptive95"][1] <= .25 for a in ("first","second","revised_second")),
                maxima={k:max(x[k] for x in all_pairs+authorized) for k in (*bounds07.ERRORS,"drift")},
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
