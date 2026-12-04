"""Offline preservation accounting. No model, fitting or new forward."""
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
from tools.lab03 import check, get_vector, verify_addition
from tools.replay07 import fixed, verify


ARCHIVE = ROOT / "evidence/v0.9.0"
# Pinned at 6b5b276. This manifest binds the donor and recipient assignments
# as well as the archived scalar scores and historical fixed-donor trace.
MANIFEST = "1a59dfd734b81632d71d83ac3a1e5e3ac5273121da92b41aac2a2a9a22ed84a5"
PROSE = (([760,11619,5617,264], 22081), ([760,73237,13456,13847,279], 29363))
TOL = 1e-10


def compare(reference, candidate):
    """Compare two verified single-pair receipts. Deltas are candidate minus reference in nats."""
    for row in (reference, candidate):
        for field in ("recipient", "donor", "base", "logits"):
            key = row.get(field)
            check(isinstance(key, str) and re.fullmatch("[0-9a-f]{64}", key), "Bad hash: "+field)
        check(type(row.get("target")) is int and 0 <= row["target"] < 248320, "Invalid target")
        for field in ("excess", "kl_pq"):
            check(type(row.get(field)) in (float, int) and math.isfinite(row[field]), "Invalid score")
        check(row["kl_pq"] >= -TOL and row.get("passed", True) is True, "Unverified score")
    for field in ("recipient", "donor", "base", "target"):
        check(reference[field] == candidate[field], "Unmatched "+field)
    same = reference["logits"] == candidate["logits"]
    loss = candidate["excess"] - reference["excess"]
    kl = candidate["kl_pq"] - reference["kl_pq"]
    check(not same or max(abs(loss), abs(kl)) <= TOL, "Identical logits with inconsistent scores")
    return dict(same_logits=same, excess_delta=loss, kl_delta=kl)


def _pinned():
    data = (ARCHIVE/"sha256.json").read_bytes()
    check(sha256(data).hexdigest() == MANIFEST, "v0.9 manifest drift")
    entries = json.loads(data)
    for path in (ARCHIVE/"trace.jsonl", ARCHIVE/"summary.json", ROOT/"evidence/v0.3.0/trace.jsonl"):
        check(sha256(path.read_bytes()).hexdigest() == entries[path.relative_to(ROOT).as_posix()],
              "Archived assignment drift")


def archive():
    """Rescore six v0.9 exposures and the separate original fixed six, without new inference."""
    _pinned()
    old = json.loads((ARCHIVE/"summary.json").read_bytes())
    trace = map(json.loads, (ARCHIVE/"trace.jsonl").read_bytes().splitlines())
    cases = {x["case_id"]:x for x in trace if x["kind"] == "case"}
    published = {(x["group"],x["arm"]):x for x in old["scores"]}
    rows, errors = [], []
    for g,(prefix,y) in enumerate(PROSE):
        recipient = cases[f"{g}/prose"]
        ctrl = recipient["control"]
        base, = ctrl["pairs"]
        check(ctrl["inputs"] == [prefix] and ctrl["prefix"] == prefix
              and base["base"] == base["live"] and base["applied"] == 0, "Wrong prose baseline")
        z = get_vector(ARCHIVE, base["base"], 248320)
        h = get_vector(ARCHIVE, recipient["recipient"], 2048)
        expected = (("first",g,0),("second",g,1),("wrong",1-g,0))
        for item,(arm,owner,pos) in zip(recipient["forced"], expected, strict=True):
            source = cases[f"{owner}/latest"]
            donor = source["reads"][pos]
            check((item["owner"],item["position"],item["donor"]) == (owner,pos,donor["donor"])
                  and item["norm"] == donor["norm"] == source["reply"]["steps"][pos]["displacement"]
                  and math.isclose(item["norm"],item["actual"],rel_tol=.001), "Wrong source or strength")
            verify_addition(ARCHIVE, h, item["donor"], item["norm"], item["actual"])
            score = verify(z, get_vector(ARCHIVE,item["logits"],248320), y)
            prior = published[g,arm]
            check(score["passed"] and prior["passed"] and score["changed_top"] == prior["changed_top"],
                  "Archived numerical failure")
            errors.extend(abs(score[k]-prior[k]) for k in
                          ("before_nll","after_nll","excess","kl_pq","term","range","kl_bound","max_excess"))
            rows.append(dict(group=g,arm=arm,owner=owner,position=pos,target=y,base=base["base"],
                             recipient=recipient["recipient"],donor=item["donor"],logits=item["logits"],
                             norm=item["norm"],actual=item["actual"],**score))
    arms = {}
    for arm in ("first","second","wrong"):
        group = [x for x in rows if x["arm"] == arm]
        losses = [x["excess"] for x in group]
        summary = dict(excess=mean(losses),kl_pq=mean(x["kl_pq"] for x in group),
                       worst=max(losses),recipients=losses)
        prior = old["arms"][arm]
        errors.extend(abs(summary[k]-prior[k]) for k in ("excess","kl_pq"))
        if arm != "wrong":
            # With two history units the four ordered bootstrap means have
            # percentile endpoints at the two observed history means.
            summary.update(descriptive95=sorted(losses),passed=max(losses)<=.25)
            check(summary["passed"] == old["forced_pass"][arm], "Archived gate drift")
            errors.extend(abs(a-b) for a,b in zip(sorted(losses),prior["descriptive95"],strict=True))
        # Cross-stream swaps couple recipients, so they have no independent interval.
        arms[arm] = summary
    historical = fixed()
    errors.extend(abs(historical[k]-old["historical"][k]) for k in ("excess","kl","upper"))
    check(max(errors) <= TOL, "Published v0.9 score drift")
    return dict(passed=True, scientific="HOLD", source="v0.9.0 archive", new_forwards=0,
                rows=rows, arms=arms, historical=historical, max_score_drift=max(errors))


if __name__ == "__main__":
    print(json.dumps(archive(), allow_nan=False, sort_keys=True, indent=2))
