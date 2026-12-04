"""Offline functional recount. Requires only the standard library."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import mean, median
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = "dc584baadf7867c7fe23969d795214a2300a5b13"
FREEZE = "9eba14b9580c21e9e4e6c5c20499ea59a5c8f255"
EVIDENCE = ROOT / "evidence" / "v0.2.0"
# Independent preflight from the pinned GGUF. No runtime module imports these labels.
FIXTURES = (
    ("robin",95180,"blue blue",[6105,6105],"lake",21128,"green!",[5983,0],"gold",[6414]),
    ("river",14367,"white white",[4022,4022],"moon",17257,"silver;",[14527,26],"orange...",[18016,1076]),
    ("cloud",9158,"dark dark",[6121,6121],"forest",13245,"yellow...",[13358,1076],"purple!",[24142,0]),
)
PROMPTS = (("The blue bicycle rolled down the",23198),("A small bell rang at",35915),
           ("The kitchen window faced the",13159),("Light rain fell on the",14693),
           ("Three paper boats crossed the",34393),("Warm soup filled the",18632))
ARMS = ("raw","repaired","B_gate","untouched")
CASES = ("initial","other","latest","retained")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(["git","-C",str(ROOT),*args])


def history():
    if __package__:
        from .replay import recount as previous_recount
    else:
        from replay import recount as previous_recount
    check(previous_recount(ROOT/"evidence/smoke")==json.loads((ROOT/"evidence/summary.json").read_bytes()),
          "Historical recount changed")
    original = json.loads((ROOT/"evidence/sha256.json").read_bytes())
    check(git("show",ORIGINAL+":evidence/sha256.json")==(ROOT/"evidence/sha256.json").read_bytes(),
          "Original manifest changed")
    check(not git("diff","--name-only",ORIGINAL,"--","evidence/smoke","evidence/summary.json",
                  "evidence/iwt-reference.json","evidence/information.json","endogen/bank.py",
                  "endogen/state.py","endogen/address.py","endogen/text.py","endogen/relevance.py",
                  "endogen/persistence.py","endogen/backbone.py","endogen/gguf_weights.py",
                  "endogen/qwen_gguf.py","endogen/diagnostics.py","endogen/cli.py","endogen/markers.json"),"Historical inputs or invariant engine changed")
    for name,digest in original.items():
        check(sha(git("show",ORIGINAL+":"+name))==digest,"Wrong v0.1 artifact "+name)
    check(git("rev-parse",FREEZE+"^").decode().strip()==ORIGINAL,"Changed parent")
    git("merge-base","--is-ancestor",FREEZE,"HEAD")
    check(not git("diff","--name-only",FREEZE,"--","endogen","tools/smoke02.py","tools/smoke.py",
                  "tools/punctuation_case.py","docs/SMOKE02.md","tests/test_reader02.py"),"Changed smoke freeze")


def fresh_pair(rows, fn):
    values = [mean(fn(r) for r in rows if r["group"]==g) for g in (1,2)]
    samples = sorted(mean(xs) for xs in itertools.product(values,repeat=2))
    return dict(fresh_means=values,mean=mean(values),percentile95=[samples[0],samples[-1]])


def verify_step(step, y, p, outputs, reply):
    check(step["target"]==y and step["position"]==p and step["member"] and step["confidence"]>0,
          "Wrong ordinal or inactive")
    old = min(step["raw_proposal"],step["white_proposal"])
    expected = step["raw_proposal"] if step["old_gap"]>=math.log(2)/2 else old
    check(old==step["raw_gain"] and expected==step["repaired_gain"]==reply["steps"][p]["gain"]
          and 0<old<=expected<=.300001,"Changed gain rule")
    for arm in ("raw","repaired"):
        x=step[arm]
        check(x["winner"]==outputs[arm][p] and
              math.isclose(x["margin"],x["target_logit"]-x["rival_logit"],rel_tol=2e-6,abs_tol=2e-5),
              "Inconsistent native winner or margin")
        sign_test = step["base_margin"] + step[arm+"_gain"]*step["axis_margin"]
        check(abs(sign_test)<1e-4 or (step[arm+"_margin"]>0)==(sign_test>0),"Ray comparison drift")
    check(step["raw_bank_top"]==step["bank"]["winner"] and step["stop"]==reply["steps"][p]["stop"],
          "Diagnostic mismatch")


def recount(folder):
    rows=list(map(json.loads,(folder/"trace.jsonl").read_bytes().splitlines()))
    resource=json.loads((folder/"resource.json").read_bytes())
    check(resource["exit_code"]==0 and resource["reason"]=="exit" and
          resource["wall_seconds"]<=resource["limit_seconds"]==600 and
          2_034_237_440<=resource["peak_tree_rss_bytes"]<=resource["limit_bytes"]==48*1024**3,
          "Missing worker-tree evidence or limit exceeded")
    check(Counter(x["kind"] for x in rows)==Counter(load=1,reset=1,closed=1,command=39,recall=12,prose=6),
          "Incomplete smoke")
    previous=list(map(json.loads,(ROOT/"evidence/smoke/trace.jsonl").read_bytes().splitlines()))
    load,reset=rows[:2]
    check(all(load[k]==previous[0][k] for k in ("model","library","metric","gate","threads","frozen"))
          and load["frozen"] and rows[-1]["kind"]=="closed" and rows[-1]["cpu_seconds"]>0,"Asset drift")
    check(reset["status"]=="PASS" and reset["full_vocabulary_size"]==248320 and reset["reference_frames_valid"]
          and reset["between_histories_max_logit_difference"]<=.001 and len(reset["history_comparisons"])==2
          and all(a["trace_valid"] and a["same_unrestricted_winner"] and
                  max(a["max_logit_error"],a["attention_max_error"],a["convolution_max_error"])<=.001
                  for a in reset["history_comparisons"]),"Reset discrepancy")
    recall,prose,ops=[],[],[]
    for g,(k,ki,a,ai,u,ui,b,bi,c,ci) in enumerate(FIXTURES):
        stream=[r for r in rows if r.get("group")==g]
        cmd=[r for r in stream if r["kind"]=="command"]
        expected=[(f"/teach {k} color {a}","taught"),(f"/teach {u} color {b}","taught"),
                  ("/reset","context_reset"),("/status","ok"),(f"/replace {k} color {c}","replaced"),
                  ("/reset","context_reset"),("/rollback","rolled_back"),("/query lamp color","abstain"),
                  (f"/query {k} size","abstain"),(f"/query {FIXTURES[g-1][4]} color","abstain"),
                  (f"/forget {k} color","forgotten"),(f"/query {k} color","abstain"),("/status","ok")]
        check([(r["command"],r["result"]["status"]) for r in cmd]==expected,"Incorrect console operation")
        check([r["result"]["slots"] for r in cmd if "slots" in r["result"]]==
              [2,4,4,4,2+len(ci),2+len(ci),4,2,2] and cmd[3]["result"]["disk_bytes"]==1031449 and
              cmd[-1]["result"]["disk_bytes"]==515765 and cmd[-1]["result"]["state_bytes"]==515684,
              "Changed capacity or rollback")
        questions=[r for r in stream if r["kind"]=="recall"]
        for r,case,key,tok,answer,target in zip(questions,CASES,(k,u,k,u),(ki,ui,ki,ui),
                                                 (a,b,c,b),(ai,bi,ci,bi),strict=True):
            out,reply=r["predictions"],r["reply"]
            check(r["query"]==[6171,tok,2002,1829,869] and r["command"]==f"/query {key} color"
                  and r["target"]==target and r["roundtrip"] and r["decoded_target"]==" "+answer
                  and r["case"]==case and set(out)==set(ARMS) and len(out["untouched"])==4
                  and reply["tokens"]==out["repaired"] and reply["active"]
                  and [s["stop"] for s in reply["steps"]]==[False]*(len(reply["tokens"])-1)+[True],
                  "Wrong question, tokenization or trace")
            if g==0:
                prior=next(v for v in previous if v["kind"]=="recall" and v["group"]==0 and v["case"]==case)
                check(prior["predictions"]["raw"]==out["raw"] and prior["query"]==r["query"]
                      and prior["target"]==target,"v0.1 replay mismatch")
            n=0
            for p,y in enumerate(target):
                if p>=min(len(out["raw"]),len(out["repaired"])) or out["raw"][:p]!=out["repaired"][:p]:
                    break
                verify_step(r["diagnostics"][p],y,p,out,reply)
                n+=1
            check(len(r["diagnostics"])==n,"Incomplete shared-prefix trace")
        prompts=[r for r in stream if r["kind"]=="prose"]
        check(len(prompts)==2,"Wrong prose count")
        for j,r in enumerate(prompts):
            check(r["case"]==j and (r["prompt"],r["target"])==PROMPTS[2*g+j],"Prose changed")
            for prefix in ("","raw_"):
                donor=questions[j]
                check(donor[prefix+"donor_sha256"]==r[prefix+"donor_sha256"] and
                      donor[prefix+"donor_norm"]==r[prefix+"donor_norm"]>0 and
                      math.isclose(r[prefix+"donor_norm"],r[prefix+"actual_norm"],rel_tol=.001),"Invalid exposure")
            for arm in ("automatic","forced","raw_forced"):
                s=r[arm]
                check(s["before_nll"]==r["automatic"]["before_nll"] and s["kl_pq"]>=-1e-9 and
                      abs(s["excess"]-s["after_nll"]+s["before_nll"])<1e-10 and
                      abs(s["excess"]-s["kl_pq"]-s["expected_change"]+s["target_change"])<1e-10,
                      "Loss/KL mismatch")
        recall+=questions
        prose+=prompts
        ops+=cmd
    def hit(x,arm):
        return int(x["target"]==x["predictions"][arm])
    metrics={}
    for name in ARMS:
        metrics[name]=dict(exact=sum(hit(x,name) for x in recall),
            by_group=[sum(hit(x,name) for x in recall if x["group"]==i) for i in range(3)],
            by_case={c:sum(hit(x,name) for x in recall if x["case"]==c) for c in CASES},
            prefix=sum(x["predictions"][name][:len(x["target"])]==x["target"] for x in recall),
            length=sum(len(x["predictions"][name])==len(x["target"]) for x in recall),
            repaired_minus_arm=fresh_pair(recall,lambda x:hit(x,"repaired")-hit(x,name)))
    abstain=sum(x["result"]["status"]=="abstain" and not x["result"]["active"] for x in ops)
    errors=[(x["group"],x["case"]) for x in recall if not hit(x,"repaired")]
    changed=[(x["group"],x["case"],d["position"]) for x in recall for d in x["diagnostics"]
             if d["raw_gain"]!=d["repaired_gain"]]
    checks=dict(reproduced=sum(x["group"]==0 and x["predictions"]["raw"]==[5983,220] for x in recall)==2,
                historical_fixed=metrics["repaired"]["by_group"][0]==4,
                no_losses=not any(hit(x,"raw")>hit(x,"repaired") for x in recall),
                revisions=metrics["repaired"]["by_case"]["latest"]==3,
                lengths=metrics["repaired"]["length"]==12, abstentions=abstain==12,
                fallback=all(not r["reply"]["active"] and r["max_auto_error"]<=.001 for r in prose))
    return dict(smoke_pass=all(checks.values()),checks=checks,scientific_decision="HOLD",
        arms=metrics,misses=errors,gain_changes=changed,abstentions=abstain,
        prose={arm:{k:mean(x[arm][k] for x in prose) for k in ("before_nll","after_nll","excess","kl_pq",
            "changed_top")} for arm in ("automatic","raw_forced","forced")},
        paired_forced=fresh_pair(prose,lambda x:x["forced"]["excess"]-x["raw_forced"]["excess"]),
        cpu_seconds=rows[-1]["cpu_seconds"],peak_tree_rss_bytes=resource["peak_tree_rss_bytes"],
        wall_seconds=resource["wall_seconds"],median_seconds={
          "query":median(x["reply"]["seconds"] for x in recall),
          "prose_token":median(x["reply"]["seconds"] for x in prose),
          "teach":median(x["result"]["seconds"] for x in ops if x["result"]["status"]=="taught"),
          "replace":median(x["result"]["seconds"] for x in ops if x["result"]["status"]=="replaced")})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=EVIDENCE)
    p.add_argument("--print-json",action="store_true")
    p.add_argument("--history",action="store_true")
    args=p.parse_args()
    if args.history:
        history()
    result=recount(args.source)
    if args.print_json:
        print(json.dumps(result,indent=2,allow_nan=False))
    else:
        check(json.loads(json.dumps(result))==json.loads((EVIDENCE/"summary.json").read_bytes()),"Recount changed")
        for n,digest in json.loads((EVIDENCE/"sha256.json").read_bytes()).items():
            check(sha((ROOT/n).read_bytes())==digest,"Manifest drift "+n)
        print("Verified v0.2.0 receipts. Functional smoke", "PASS" if result["smoke_pass"] else "FAIL",
              "| scientific qualification HOLD")
