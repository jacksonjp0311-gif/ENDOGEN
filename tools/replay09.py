"""Independent scoring using raw synthetic receipts. Requires NumPy, never Qwen."""
import argparse
import io
import json
import math
from pathlib import Path
from statistics import mean, median
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from endogen import scope08
from tools import bounds07
from tools.lab03 import check, get_vector, verify_addition
from tools.panel09 import schedule
from tools.replay05 import FIRST, REFERENCE, HOLD, BASE, ordinals, operation, git, sha, comparable, stages
from tools.replay06 import resources, baseline
from tools.replay07 import fixed, verify
from tools.replay08 import paired, parity
import numpy as np

CURRENT = ROOT/"evidence/v0.9.0"
PREVIOUS = "eebf45229a1bc2a6fb429007d1b1d90556cd330a"
FREEZE = "9c4634a63979c381c73808a7d56c6bf9869d6c30"

# Separate scoring key from registration, outside the runtime and worker.
FACTS = (
    ((6714,38057,"rice cakes",[19052,45984]), (6714,38057,"apple pie",[22544,4208]),
     (36620,20777,"library",[6522]), (36620,1829,"silver",[14527])),
    ((21128,20777,"city park",[3177,5926]), (21128,20777,"town hall",[6092,13592]),
     (6714,13383,"peach",[69638]), (21128,3522,"robin",[95180])),
)
READS = dict(initial=0,latest=1,use=1,retained=2,sibling=3)
TASK = {"use":("Suggested snack","Suggested meeting place"),
        "retained":("Suggested meeting place","Suggested fruit"),
        "sibling":("Suggested color","Suggested contact")}
BODY = ([657,799,71364,38057,13,3648,3299,13],[657,264,569,20777,13,3648,3299,13])
PROSE = (([760,11619,5617,264],22081),([760,73237,13456,13847,279],29363))
NEGATIVE = {"general","unclear","cross","prose","absent"}
WRITES = dict(teach="taught",other="taught",field="taught",replace="replaced",forget="forgotten")


def history():
    """Verify every original tree, all retained receipts and v0.8 runtime dependencies."""
    check(git("rev-parse", FREEZE+"^").decode().strip() == PREVIOUS, "Wrong parent")
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    for tag, pin in (("",FIRST),("v0.2.0",REFERENCE),("v0.3.0",HOLD),("v0.4.0",BASE),
                     ("v0.5.0","744fede62fe9ff63611f3fcd588eb62da4273bf3"),
                     ("v0.6.0","3a40e61c663a7c4a624aa5cd594e4969bda869d5"), ("v0.7.0","a341783c9cd7861392b99d2a415a4d1c4279d2c7"),
                     ("v0.8.0",PREVIOUS)):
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
                    ("tools/","tests/","endogen/")) and path not in ("endogen/console.py","endogen/__init__.py")):
                check(sha((ROOT/path).read_bytes()) == digest, "Inherited implementation drift")
    check(not git("diff","--name-only",FREEZE,"--","endogen",":!endogen/__init__.py",
                  "tools/panel09.py","tools/smoke09.py","docs/PROTOCOL09.md",
                  "tools/bug2eval09.py","evidence/bug2eval09"), "Frozen implementation changed")


def handoff(before, after, images):
    check(before["kind"] == "exit" and before["exit_code"] == 0 and before["phase"] == "before"
          and before["incoming"] == [] and before["elapsed"] < after["elapsed"]
          and after["kind"] == "start" and after["phase"] == "after", "Invalid restart boundary")
    check(len(images) == 2 and all(x["bytes"] == 1031449 for x in images)
          and len({x["envelope"] for x in images}) == 2, "Invalid stream images")


def sessions(rows, report, partial):
    expected = []
    for phase in ("before","after"):
        kinds = ["start","load"] + (["reset_check"] if phase == "before" else []) + ["banks"]
        expected.extend((phase,k,None) for k in kinds)
        expected.extend((phase,"case",f"{g}/{c}") for g,c,_ in schedule(phase))
        expected.extend([(phase,"closed",None),(phase,"exit",None)])
    check([(x["phase"],x["kind"],x.get("case_id")) for x in rows] == expected, "Incomplete schedule")
    first, second = ([x for x in rows if x["phase"] == phase] for phase in ("before","after"))
    baseline(first)
    for part in (first,second):
        resources(report, partial, part[:-1])
        check(len({x["process"] for x in part[:-1]}) == 1 and part[-1]["exit_code"] == 0
              and part[-2]["elapsed"] <= part[-1]["elapsed"] <= report["wall_seconds"], "Exit receipt")
    images = first[-3]["after"]
    handoff(first[-1], second[0], images)
    check(first[0]["process"] != second[0]["process"] and first[-1]["child"] != second[-1]["child"]
          and second[-1]["incoming"] == sorted(x["envelope"] for x in images)
          and second[2]["images"] == images, "State or process discontinuity")
    check(all(first[1][k] == second[1][k] for k in ("model","library","template","threads","frozen",
                                                      "python","torch")), "Backbone drift")
    return first, second


def transition(row, states, g, case):
    other = 1-g
    out = row["after"]
    check(row["before"] == states and len(out) == 2 and out[other] == states[other], "Stream drift")
    for k in ("active","envelope"):
        check(len(out[g][k]) == 64 and (states[g][k] != out[g][k]) == (case in WRITES), "Mutation drift")
    size = 515765 if case == "forget" else 1031449 if case in WRITES else states[g]["bytes"]
    check(out[g]["bytes"] == size, "Unexpected persistent bytes")
    return out


def routing(rows):
    def div(a,b):
        return a/b if b else None
    tp,fp,fn,tn = [sum(x["active"] == active and x["relevant"] == relevant for x in rows)
                   for active,relevant in ((1,1),(1,0),(0,1),(0,0))]
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=div(tp,tp+fp), recall=div(tp,tp+fn),
                error_event_rate=div(fp,len(rows)), false_positive_rate=div(fp,fp+tn))


def event_cost(pairs):
    """Only targeted irrelevant requests, each paired with the same bypass."""
    errors = [x["excess"] for x in pairs if x["active"]]
    return dict(n=len(pairs), errors=len(errors), frequency=len(errors)/len(pairs),
                observed_contribution=sum(errors)/len(pairs),
                conditional_excess=mean(errors) if errors else None)


def reference(line):
    try:
        return scope08.translate(line, True)
    except scope08.Clarify:
        return "clarify"


def baseline_routes(comparisons):
    """Grade v0.8 translation only. Never apply historical edits or infer its answers."""
    addresses = (("favorite snack","favorite snack","oak venue","oak color"),
                 ("lake venue","lake venue","favorite fruit","lake contact"))
    result = []
    for g in (0,1):
        group = {x["case"]:x["reference"] for x in comparisons if x["group"] == g}
        hit = {c:group[c] == "/query "+addresses[g][index] for c,index in READS.items()}
        result.append(dict(group=g, direct=sum(hit[c] for c in hit if c not in TASK),
                           contextual=sum(hit[c] for c in TASK), general=group["general"].startswith("/chat "),
                           unclear=group["unclear"] == "clarify",
                           conditional_write=group["conditional"].startswith("/replace "),
                           corrected=group["replace"].startswith("/replace ")))
    return result


def check_intent(reply, case, g):
    check(reply["source"] == "remembered_assertion" and reply["active"]
          and reply["intent"] == ("contextual" if case in TASK else "direct")
          and reply.get("use") == (TASK[case][g] if case in TASK else None), "Attribution or task drift")


def recount(folder=CURRENT):
    rows = list(map(json.loads,(folder/"trace.jsonl").read_bytes().splitlines()))
    report = json.loads((folder/"resource.json").read_bytes())
    partial = json.loads((folder/"resource.partial.json").read_bytes())
    first, second = sessions(rows,report,partial)
    states = first[3]["images"]
    check(len(states) == 2 and states[0]["active"] == states[1]["active"]
          and all(x["bytes"] == 515765 for x in states), "Nonempty starting streams")
    seen, donors, matched = set(), {}, {}
    decisions, outcomes, effects, chats, scores, comparisons = [],[],[],[],[],[]
    # Inference is already complete. No scorer input is sent to a live session.
    def vector(key, size=248320):
        seen.add(key)
        return get_vector(folder,key,size)

    for phase, part in (("before",first),("after",second)):
        cases = [x for x in part if x["kind"] == "case"]
        for row, (g,case,line) in zip(cases,schedule(phase),strict=True):
            check(row["line"] == line, "Unexpected input")
            states = transition(row,states,g,case)
            reply = row["reply"]
            n = len(reply.get("tokens",[]))
            check(row["forwards"] == row["observations"] == n, "Forward mismatch")
            check(row["active"] == any(x["displacement"] > 0 for x in reply.get("steps",[])),
                  "Displacement receipt mismatch")
            if case in READS or case in NEGATIVE:
                decisions.append(dict(group=g,case=case,active=row["active"],relevant=case in READS))
            if case in READS or case in NEGATIVE or case in ("conditional","replace"):
                comparisons.append(dict(group=g,case=case,reference=reference(line),actual=reply["status"]))
            if case in READS:
                key,rel,value,target = FACTS[g][READS[case]]
                check_intent(reply,case,g)
                check(reply["status"] == "answer" and row["active"] and "unverified" in row["display"]
                      and reply["text"] in row["display"] and reply.get("use","") in row["display"],
                      "Missing native answer")
                checks = ordinals(reply,target)
                exact = reply["tokens"] == target and reply["text"] == value
                stop = [x["stop"] for x in reply["steps"]] == [False]*(len(target)-1)+[True]
                outcomes.append(dict(group=g,case=case,exact=exact,stop=stop,ordinals=checks,
                                     seconds=reply["seconds"],text=reply["text"]))
                for i,(read,step) in enumerate(zip(row["reads"],reply["steps"],strict=True)):
                    check(read["prefix"] == [6171,key,2002,rel,869]+reply["tokens"][:i], "Prefix drift")
                    d = read["donor"]
                    vector(d,2048)
                    check(read["norm"] == step["displacement"] > 0, "Altered gain")
                    verify_addition(folder,vector(read["recipient"],2048),d,read["norm"],read["actual"])
                    z = vector(read["logits"])
                    check(int(z.argmax()) == reply["tokens"][i], "Native winner drift")
                    if case == "latest":
                        donors[g,i] = d
                        matched[g,i] = read
                    if case == "use":
                        check(read == matched[g,i], "Mismatched direct and contextual computation")
                    effects.append(dict(group=g,case=case,position=i,
                                        **verify(vector(read["base"]),z,target[i] if i<len(target) else None)))
            elif case in ("general","prose"):
                chat = case == "general"
                prefix = ([248045,846,198,*BODY[g],248046,198,248045,74455,198,248068,271,248069,271]
                          if chat else PROSE[g][0])
                check(reply["source"] == "frozen_model" and not row["active"], "False activation")
                pairs = parity(row["control"],reply,prefix,chat,vector)
                if chat:
                    chats.append(dict(group=g,text=reply["text"],stop=row["control"]["stop"],
                                      steps=[verify(a,b) for a,b in pairs]))
                    continue
                base, live = pairs[0]
                y = PROSE[g][1]
                scores.append(dict(group=g,arm="automatic",active=row["active"],**verify(base,live,y)))
                h = vector(row["recipient"],2048)
                for item,(owner,pos,arm) in zip(row["forced"],((g,0,"first"),(g,1,"second"),
                                                             (1-g,0,"wrong")),strict=True):
                    d = donors[owner,pos]
                    check((item["owner"],item["position"],item["donor"]) == (owner,pos,d)
                          and math.isclose(item["norm"],item["actual"],rel_tol=.001),"Donor drift")
                    verify_addition(folder,h,d,item["norm"],item["actual"])
                    scores.append(dict(group=g,arm=arm,**verify(base,vector(item["logits"]),y)))
            else:
                check(n == 0 and not row["active"], "Unexpected generation")
                if case in ("default","enable","restart","optin","off"):
                    stages(reply,"scope")
                    check(reply["status"] == "scope" and reply["enabled"] == (case in ("enable","optin")),
                          "Opt-in drift")
                elif case in ("unclear","conditional"):
                    stages(reply,"ambiguous")
                    check(reply["status"] == "error" and "Please clarify" in row["display"], "Clarification")
                else:
                    kind = WRITES.get(case, "ok" if case in ("saved","end") else
                                      "abstain" if case in ("cross","absent") else "context_reset")
                    check(reply["status"] == kind, "Operation drift")
                    operation(reply,kind,line)
                    if kind == "abstain":
                        check(reply["intent"] == ("direct" if case == "cross" else "contextual"), "Miss route")
                    else:
                        occupancy = {"teach":(1,2),"other":(2,3),"forget":(2,2),"reload":(2,2),"end":(2,2)}
                        check((reply["facts"],reply["slots"]) == occupancy.get(case,(3,4)), "Occupancy drift")
                    if kind == "ok":
                        check(reply["state_bytes"] == 515684 and reply["capacity"] == 61
                              and reply["quarantined"] == 0, "Bank drift")
                    if case in WRITES or kind == "ok":
                        check(reply["disk_bytes"] == states[g]["bytes"], "File drift")
    check({p.name for p in (folder/"vectors").iterdir()} == {k+".f32.gz" for k in seen}, "Vector inventory")
    check((len(scores),len(chats),len(outcomes),len(decisions)) == (8,2,10,20), "Incomplete evidence")
    arms = {}
    for name in ("automatic","first","second","wrong"):
        group = [x for x in scores if x["arm"] == name]
        check([x["group"] for x in group] == [0,1], "Pairing drift")
        arms[name] = {k:mean(x[k] for x in group) for k in ("before_nll","after_nll","excess","kl_pq")}
        arms[name]["recipients"] = [x["excess"] for x in group]
        if name != "wrong":
            arms[name]["descriptive95"] = paired(arms[name]["recipients"])["descriptive95"]
    cost = event_cost([s for s in scores if s["arm"]=="automatic"])
    measures = scores + effects + [x for chat in chats for x in chat["steps"]]
    numerical = all(x["passed"] for x in measures)
    original = fixed()
    by_context = [routing([x for x in decisions if x["group"] == g]) for g in (0,1)]
    metrics = routing(decisions)
    paired_stats = {k:paired([x[k] for x in by_context]) for k in ("precision","recall","false_positive_rate")}
    paired_stats["exact"] = paired([mean(x["exact"] for x in outcomes if x["group"] == g) for g in (0,1)])
    for k in ("before_nll","after_nll","excess","kl_pq"):
        paired_stats["authorized_"+k] = paired([mean(x[k] for x in effects if x["group"] == g and x[k] is not None)
                                               for g in (0,1)])
    exact = sum(x["exact"] for x in outcomes)
    stops = sum(x["stop"] for x in outcomes)
    bank = [item for x in outcomes for item in x["ordinals"]]
    latency = {}
    for label, names in (("read",READS),("task",TASK),("direct",("initial","latest")),
                         ("chat",("general",)),("teach",("teach","other","field")),("replace",("replace",)),
                         ("forget",("forget",))):
        latency[label] = median(x["reply"]["seconds"] for x in rows if x["kind"] == "case"
                                and x["case_id"].split("/")[1] in names)
    per_intent = {k:sum(x["exact"] for x in outcomes if (x["case"] in TASK) == b)
                  for k,b in (("direct",False),("contextual",True))}
    return dict(exact_by_intent=per_intent,eligible=bool(exact==stops==10 and numerical and metrics["fp"]==metrics["fn"]==0),
                scientific="HOLD",contexts=2,exact=exact,stops=stops,clarified=2,conditional_blocked=2,
                accepted=10,abstentions=4,routing=metrics,by_context=by_context,paired=paired_stats,
                route_rows=decisions,reference=comparisons,reference_scores=baseline_routes(comparisons),event_cost=cost,
                chat=chats,arms=arms,historical=original,numerical=numerical,authorized=effects,
                scores=scores,outcomes=outcomes,bank_hits=sum(x["bank_top"]==x["target"] for x in bank),
                tokens=len(bank),native_hits=sum(x["native_top"]==x["target"] for x in bank),
                forced_pass={a:arms[a]["descriptive95"][1] <= .25 for a in ("first","second")},
                maxima={k:max(x[k] for x in measures) for k in (*bounds07.ERRORS,"drift")},
                median_seconds=latency,worker_cpu_seconds=[first[-2]["cpu"],second[-2]["cpu"]],
                resource={k:v for k,v in report.items() if k!="checkpoints"})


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
