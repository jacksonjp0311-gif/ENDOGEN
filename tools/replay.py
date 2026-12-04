"""Independent, standard-library recount. No model, no inference and no fitting."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
CASES = ("initial", "other", "latest", "retained")
ARMS = ("raw", "B_gate", "B_gate_structural", "untouched")
# Scoring-only tokenization of the explicit public fixtures, never loaded by the app.
KEYS = (("robin",95180,"lake",21128),("bird",11619,"tree",4757))
ANSWERS = (("blue blue",[6105,6105],"green!",[5983,0],"gold",[6414]),
           ("red red",[2438,2438],"pink!",[17676,0],"black",[3565]))
PROSE = (("A neat stack of clean",23702),("The wooden bench was",23235),
         ("Fresh bread smells",1603),("A clock hangs above the",5817))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def clustered(groups):
    """Enumerate every ordered resample of the two whole streams."""
    a,b=groups
    draws=sorted([(i+j)/2 for i in groups for j in groups])
    return dict(context_means=groups,mean=(a+b)/2,percentile95=[draws[0],draws[-1]])


def recount(folder):
    records=[json.loads(line) for line in (folder/"trace.jsonl").read_bytes().splitlines()]
    resource=json.loads((folder/"resource.json").read_bytes())
    require(resource["exit_code"]==0 and resource["reason"]=="exit" and
            resource["wall_seconds"]<=600,"Worker limit")
    require(Counter(x["kind"] for x in records)==
            Counter(load=1,reset=1,closed=1,command=26,recall=8,prose=4),"Incomplete command census")
    model,reset=records[:2]
    require(records[-1]["kind"]=="closed" and model["frozen"] and model["threads"]==8
            and model["model"]=="671e47e0ec53c665d048b98c3ecbfd5236b5ca9c3e02ed19fc8f81f7b85140c7"
            and model["library"]=="645538131f61107314a1fb38ee43b392ce76a16d1a6811f065b693c9552d8e18"
            and model["gate"]=="efc1599c0ad6e023547aebbfc2d8653c8a80d46ca90f20777fbfd047a543ef8c"
            and model["metric"]=="62c247b131d931bd202e424db7b72c8615b2bc8ca87f7e7efbff0435dec57ef3","Asset drift")
    require(reset["status"]=="PASS" and reset["reference_frames_valid"] and
            reset["between_histories_max_logit_difference"]<=.001 and reset["full_vocabulary_size"]==248320
            and len(reset["history_comparisons"])==2 and all(t["trace_valid"] and t["same_unrestricted_winner"]
            and max(t["max_logit_error"],t["attention_max_error"],t["convolution_max_error"])<=.001
            for t in reset["history_comparisons"]),"Missing reset evidence")
    recall,prose,commands=[],[],[]
    for g,(k,ki,u,ui) in enumerate(KEYS):
        a,ai,b,bi,c,ci=ANSWERS[g]
        grid=[x for x in records if x.get("group")==g]
        rows=[x for x in grid if x["kind"]=="recall"]
        language=[x for x in grid if x["kind"]=="prose"]
        ops=[x for x in grid if x["kind"]=="command"]
        expected=[(f"/teach {k} color {a}","taught"),(f"/teach {u} color {b}","taught"),
                  ("/reset","context_reset"),("/status","ok"),(f"/replace {k} color {c}","replaced"),
                  ("/reset","context_reset"),("/rollback","rolled_back"),("/query lamp color","abstain"),
                  (f"/query {k} size","abstain"),(f"/query {KEYS[1-g][0]} color","abstain"),
                  (f"/forget {k} color","forgotten"),(f"/query {k} color","abstain"),("/status","ok")]
        require([(o["command"],o["result"]["status"]) for o in ops]==expected,"Wrong operation")
        require([o["result"]["slots"] for o in ops if "slots" in o["result"]]==[2,4,4,4,3,3,4,2,2],
                "Occupancy mismatch")
        require(ops[-1]["result"]["disk_bytes"]==515765 and ops[3]["result"]["disk_bytes"]==1031449,
                "Unexpected persistence")
        for x,case,key,key_id,answer in zip(rows,CASES,(k,u,k,u),(ki,ui,ki,ui),(ai,bi,ci,bi),strict=True):
            reply=x["reply"]
            require(x["query"]==[6171,key_id,2002,1829,869] and x["case"]==case and x["target"]==answer
                    and x["command"]==f"/query {key} color" and set(x["predictions"])==set(ARMS)
                    and x["predictions"]["raw"]==reply["tokens"] and reply["active"]
                    and len(reply["steps"])==len(reply["tokens"]) and
                    [s["stop"] for s in reply["steps"]]==[False]*(len(reply["tokens"])-1)+[True],
                    "Recall input or trace mismatch")
        require(len(language)==2,"Missing prose pair")
        for j,x in enumerate(language):
            donor=rows[j]
            require((x["prompt"],x["target"])==PROSE[2*g+j] and x["case"]==j and
                    x["donor_sha256"]==donor["donor_sha256"] and x["donor_norm"]==donor["donor_norm"]>0
                    and math.isclose(x["actual_norm"],x["donor_norm"],rel_tol=.001),"Donor mismatch")
            for arm in ("automatic","forced"):
                v=x[arm]
                require(abs(v["excess"]-v["after_nll"]+v["before_nll"])<1e-10 and
                        abs(v["excess"]-v["kl_pq"]-v["expected_change"]+v["target_change"])<1e-10
                        and v["kl_pq"]>=-1e-10,"Distortion identity mismatch")
        commands+=ops
        prose+=language
        recall+=rows
    def pair(data,fn):
        return clustered([mean(fn(x) for x in data if x["group"]==i) for i in (0,1)])
    def hit(x,name):
        return int(x["predictions"][name]==x["target"])
    metrics={}
    for arm in ARMS:
        metrics[arm]=dict(exact=sum(hit(x,arm) for x in recall),
            by_case={case:sum(hit(x,arm) for x in recall if x["case"]==case) for case in CASES},
            length=sum(len(x["predictions"][arm])==len(x["target"]) for x in recall),
            prefix=sum(x["predictions"][arm][:len(x["target"])]==x["target"] for x in recall),
            raw_minus_arm=pair(recall,lambda x:hit(x,"raw")-hit(x,arm)))
    return dict(qualification="HOLD",peak_worker_rss=None,memory_limit_verified=False,groups=2,queries=len(recall),arms=metrics,
                abstentions=sum(x["result"]["status"]=="abstain" and not x["result"]["active"] for x in commands),
                false_prose_routes=sum(x["reply"]["active"] for x in prose),
                max_automatic_logit_error=max(x["max_auto_error"] for x in prose),
                max_integral_error=max(x["forced"]["integral_error"] for x in prose),
                distortion={arm:{k:pair(prose,lambda x:x[arm][k]) for k in
                            ("before_nll","after_nll","excess","kl_pq")} for arm in ("automatic","forced")},
                median_seconds={k:median(v) for k,v in {
                    "query":[x["reply"]["seconds"] for x in recall],
                    "prose_token":[x["reply"]["seconds"] for x in prose],
                    "teach":[x["result"]["seconds"] for x in commands if x["result"]["status"]=="taught"],
                    "replace":[x["result"]["seconds"] for x in commands if x["result"]["status"]=="replaced"]
                }.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=ROOT/"evidence/smoke")
    p.add_argument("--print-json",action="store_true")
    args=p.parse_args()
    rec=recount(args.source)
    if args.print_json:
        print(json.dumps(rec,indent=2,allow_nan=False))
    else:
        require(rec==json.loads((ROOT/"evidence/summary.json").read_bytes()),"Recount changed")
        manifest=json.loads((ROOT/"evidence/sha256.json").read_bytes())
        if (ROOT/"tools/replay02.py").is_file():
            # The old manifest pins source and documentation to the original commit.
            from replay02 import history
            history()
        else:
            for name,sha in manifest.items():
                require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==sha,"Changed artifact "+name)
        print("Smoke and manifest verified. Historical forced preservation remains HOLD.")
