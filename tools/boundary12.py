"""Read-only v0.12 audit. No model, application or historical scorer imports."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import fmean
import argparse
import gzip
import json
import math
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
V11 = ROOT / "evidence/v0.11.0"
FIXED = ROOT / "evidence/v0.3.0"
RESULT = ROOT / "evidence/boundary12/audit.json"
PIN = "e3ff06c0be934d82f0d15379c29ee677b3b29280434e7b7411e6fa074119fe1d"
EPS = 1e-10
LIMIT = .25
# Transcribed from PROTOCOL11, independently of predictions. Evaluation only.
TARGETS = (
    ((18594,), (7478, 15530), (13159,), (13358,)),
    ((2812,), (20196, 13592), (27415,), (95201,)),
    ((9054,), (6561, 24146), (13626,), (3209,)),
)
PROSE = (10709, 3807, 12681)
READS = dict(initial=0, latest=1, use=1, retained=2, sibling=3)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def archive():
    data = (V11/"sha256.json").read_bytes()
    require(digest(data) == PIN, "Unknown archive manifest")
    entries = json.loads(data)
    for key, expected in entries.items():
        path = (ROOT/key).resolve()
        require(path.is_relative_to(ROOT) and digest(path.read_bytes()) == expected, key)
    return len(entries)


def vector(folder, key, size=248320):
    require(len(key) == 64 and set(key) <= set("0123456789abcdef"), "Bad vector ID")
    data = gzip.decompress((folder/"vectors"/(key+".f32.gz")).read_bytes())
    require(len(data) == 4*size and digest(data) == key, "Wrong vector bytes")
    v = np.frombuffer(data, dtype="<f4")
    require(np.isfinite(v).all(), "Invalid vector")
    return v


def addition(folder, h, donor, norm, actual):
    x, d = (vector(folder, k, 2048) for k in (h, donor))
    # Match the archived fp32 addition, then measure norms in double precision.
    changed = x+d
    for v, declared in ((d, norm), (changed-x, actual)):
        require(declared > 0 and math.isclose(math.sqrt(float(np.square(v, dtype=float).sum())),
                                              declared, rel_tol=2e-6), "Missing or altered displacement")
    return digest(changed.astype("<f4").tobytes())


def lse(z):
    maximum = float(z.max())
    return maximum + math.log(float(np.exp(z-maximum).sum()))


def event_kl(lp, lq, mask):
    """Partition the vocabulary. Sum complements directly to avoid 1 - rounded_mass."""
    require(mask.shape == lp.shape == lq.shape and mask.dtype == np.bool_, "Invalid event")
    if not mask.any() or mask.all():
        return 0.
    result = 0.
    for part in (mask, ~mask):
        a, b = lse(lp[part]), lse(lq[part])
        result += math.exp(a)*(a-b)
    return result


@lru_cache(maxsize=2)
def rule(order):
    t, w = np.polynomial.legendre.leggauss(order)
    return tuple(zip((t+1)/2, w/2))


def integrated(z, d, order):
    if not np.ptp(d):
        return 0.
    terms = []
    for t, w in rule(order):
        scores = z+t*d
        prob = np.exp(scores-scores.max())
        prob /= prob.sum()
        var = np.sum(prob*np.square(d-np.sum(prob*d)))
        terms.append(float((1-t)*w*var))
    return math.fsum(terms)


def measure(z, changed, y=None):
    z, b = (np.asarray(x, dtype=np.float64) for x in (z, changed))
    require(z.ndim == 1 and z.size and z.shape == b.shape and np.isfinite(z).all()
            and np.isfinite(b).all(), "Expected paired finite vectors")
    require(y is None or (type(y) is int and 0 <= y < len(z)), "Invalid target")
    # Direct full-distribution calculation, then tilted and path identities.
    lp, lq = z-lse(z), b-lse(b)
    losses = lp-lq
    p = np.exp(lp)
    d = b-z
    c = lse(lp+d)
    r = float(np.ptp(d))
    kl = float(np.sum(p*losses))
    mean_d = float(np.sum(p*d))
    identity_error = max(abs(kl-(c-mean_d)), float(np.max(abs(losses-(c-d)))))
    integrals = [integrated(z, d, n) for n in (64,128)]
    integral_error = max(abs(kl-x) for x in integrals)
    require(identity_error <= EPS and integral_error <= 1e-7 and
            abs(integrals[0]-integrals[1]) <= 1e-7, "Distribution identity failed")
    require(-EPS <= kl <= r*r/8+EPS and max(abs(losses.min()), abs(losses.max())) <= r+EPS,
            "Range bound failed")
    # A label-free event as well as the singleton target when one exists.
    falling = event_kl(lp, lq, lp > lq)
    require(-EPS <= falling <= kl+EPS, "Partition bound failed")
    result = dict(kl_pq=kl, range=r, kl_upper=r*r/8, worst_excess=float(losses.max()),
                  base_mass_over_point25=float(p[losses > LIMIT].sum()), falling_binary_kl=falling,
                  identity_error=identity_error, integral_error=integral_error,
                  changed_top=int(b.argmax()), base_top=int(z.argmax()))
    if y is not None:
        binary = event_kl(lp, lq, np.arange(z.size) == y)
        change = float(losses[y])
        require(-EPS <= binary <= kl+EPS, "Target partition bound failed")
        require(abs(change-(kl+mean_d-d[y])) <= EPS, "Target decomposition failed")
        result.update(target=y, before_nll=-float(lp[y]), after_nll=-float(lq[y]), excess=change,
                      target_binary_kl=binary, kl_slack=kl-binary, relative_probability=math.exp(-change))
    return result


def grouped(rows, field, coupled=False):
    require({r["group"] for r in rows} == {0,1,2}, "Expected exactly three histories")
    means = [fmean(r[field] for r in rows if r["group"] == i) for i in range(3)]
    require(all(map(math.isfinite, means)), "Invalid history")
    result = dict(histories=means, mean=fmean(means))
    if not coupled:
        draws = sorted(fmean(x) for x in product(means, repeat=3))
        result["ci95"] = [draws[math.ceil(p*len(draws))-1] for p in (.025,.975)]
    if field == "excess":
        result["geometric_ratio"] = math.exp(-result["mean"])
        if not coupled:
            result["ratio_ci95"] = [math.exp(-v) for v in reversed(result["ci95"])]
    return result


def close(a, b):
    require(math.isfinite(a) and math.isfinite(b) and abs(a-b) <= EPS, f"Mismatch {a} vs {b}")


def check_fields(metrics, old):
    for k in ("before_nll","after_nll","excess","range","kl_pq"):
        if k in metrics:
            close(metrics[k], old[k])


def observations(records):
    """Compare actual observations, never assuming donor equality implies recipient equality."""
    reads = [r for r in records if r["arm"] == "authorized"]
    forced = [r for r in records if r["arm"] in ("first","second","wrong")]
    pairs = []
    for g in range(3):
        def first(kind):
            one, = [r for r in reads if r["group"] == g and r["case"] == kind and not r["pos"]]
            return one
        a, b = first("initial"), first("latest")
        same = all(a[k] == b[k] for k in ("prefix","recipient","base"))
        pairs.append(dict(group=g, same_query_view=same, targets=[a["target"], b["target"]],
                          different_bank=a["bank"] != b["bank"], different_donor=a["donor"] != b["donor"],
                          h_only_conflict=same and a["target"] != b["target"]))
    overlaps = {}
    for fields in [("donor",), ("recipient",), ("base",), ("recipient","donor"), ("head_input",)]:
        def keys(rows):
            return {tuple(r[k] for k in fields) for r in rows}
        u, v = keys(reads), keys(forced)
        overlaps["+".join(fields)] = dict(authorized=len(u), forced=len(v), shared=len(u & v))
    return dict(revisions=pairs, unique_observations=overlaps)


def run():
    files = archive()
    historical = json.loads((V11/"summary.json").read_bytes())
    traces = list(map(json.loads,(V11/"trace.jsonl").read_bytes().splitlines()))
    cases = {x["case_id"]: x for x in traces if x["kind"]=="case"}
    require(len(cases) == 78, "Incomplete trace")
    records, decisions = [], Counter()
    ordinal_hits = exact = stop = matched = 0
    old = historical["historical"]
    for row in map(json.loads,(FIXED/"trace.jsonl").read_bytes().splitlines()):
        if row["kind"] != "prose":
            continue
        v = row["vectors"]
        require(v["donor"] == row["donor_sha256"], "Historical donor mismatch")
        addition(FIXED, v["recipient"], v["donor"], row["donor_norm"], row["actual_norm"])
        score = measure(vector(FIXED,v["base"]), vector(FIXED,v["forced"]), row["target"])
        ref, = [x for x in old["rows"] if (x["group"],x["case"]) == (row["group"],row["case"])]
        check_fields(score, ref)
        records.append(dict(arm="fixed", group=row["group"], case=row["case"], **score))

    for g in range(3):
        for kind in (*READS, "general", "unclear", "cross", "prose", "absent"):
            row = cases[f"{g}/{kind}"]
            reply = row["reply"]
            active = any(s["displacement"] > 0 for s in reply.get("steps",[]))
            require(active == row["active"], "Activity drift")
            decisions["tp" if active and kind in READS else "fp" if active else
                      "fn" if kind in READS else "tn"] += 1
            if kind in READS:
                targets = TARGETS[g][READS[kind]]
                require(reply["status"] == "answer" and active, "Missing response")
                if kind == "latest":
                    require(row["reference"]["reads"] == row["reads"], "Unmatched reference")
                exact += tuple(reply["tokens"]) == targets
                stop += [s["stop"] for s in reply["steps"]] == [False]*(len(targets)-1)+[True]
                for pos,(frame, meta, y) in enumerate(zip(row["reads"],reply["ordinals"],targets,strict=True)):
                    require(frame["prefix"][5:] == reply["tokens"][:pos], "Generated prefix drift")
                    head = addition(V11,frame["recipient"],frame["donor"],frame["norm"],frame["actual"])
                    score = measure(vector(V11,frame["base"]),vector(V11,frame["logits"]),y)
                    require(score["changed_top"] == reply["tokens"][pos] == meta["native_top"], "Argmax drift")
                    ordinal_hits += meta["bank_top"] == y
                    ref, = [x for x in historical["authorized"]
                            if (x["group"],x["case"],x["position"]) == (g,kind,pos)]
                    check_fields(score, ref)
                    records.append(dict(arm="authorized",group=g,case=kind,pos=pos,
                                        bank=row["before"][g]["active"],head_input=head,**frame,**score))
            elif kind in ("general","prose"):
                pairs = row["control"]["pairs"]
                for pos,pair in enumerate(pairs):
                    require(not active and pair["applied"] == 0, "Bypass intervention")
                    y = PROSE[g] if kind=="prose" else None
                    score = measure(vector(V11,pair["base"]),vector(V11,pair["live"]),y)
                    if kind == "general":
                        ref = historical["chat"][g]["steps"][pos]
                    else:
                        ref, = [x for x in historical["scores"] if (x["group"],x["arm"])==(g,"automatic")]
                    check_fields(score, ref)
                    records.append(dict(arm="chat" if y is None else "automatic",group=g,pos=pos,**score))
                if kind == "general":
                    continue
                pair, = pairs
                for f,(arm,owner,pos) in zip(row["forced"], (("first",g,0), ("second",g,1),
                                                               ("wrong",(g+1)%3,0)), strict=True):
                    origin = cases[f"{owner}/latest"]["reads"][pos]
                    require((f["owner"],f["position"],f["donor"]) == (owner,pos,origin["donor"])
                            and all(f[k] == f["reference"][k] for k in ("norm","actual","logits","donor")),
                            "Mismatched exposure")
                    head = addition(V11,row["recipient"],f["donor"],f["norm"],f["actual"])
                    score = measure(vector(V11,pair["base"]),vector(V11,f["logits"]),PROSE[g])
                    ref, = [x for x in historical["scores"] if (x["group"],x["arm"]) == (g,arm)]
                    check_fields(score, ref)
                    matched += 1
                    records.append(dict(arm=arm,group=g,owner=owner,pos=pos,donor=f["donor"],
                                        base=pair["base"],recipient=row["recipient"],head_input=head,**score))
            else:
                require(not active and not row["forwards"], "Unexpected generation")
    counts = Counter(r["arm"] for r in records)
    require(counts == dict(fixed=6, authorized=21, chat=8, automatic=3, first=3, second=3, wrong=3),
            "Incomplete comparisons")
    require(all(decisions[k] == historical["routing"][k] for k in ("tp","fp","fn","tn")),
            "Decision mismatch")
    arms = {}
    for arm in sorted(counts):
        rows = [r for r in records if r["arm"] == arm]
        stats = {k:grouped(rows,k,arm=="wrong") for k in
                 ("excess","kl_pq","range","target_binary_kl","falling_binary_kl","worst_excess")
                 if k in rows[0]}
        arms[arm] = stats
        for k, metric in stats.items():
            prior = historical["paired"].get(arm+"_"+k)
            if prior:
                for key, other in (("ci95","descriptive95"), ("histories","contexts")):
                    for a,b in zip(metric[key],prior[other],strict=True):
                        close(a,b)
                close(metric["mean"],prior["mean"])
        if arm in ("first","second","fixed"):
            upper = stats["excess"]["ci95"][1]
            expected = old["passed"] if arm=="fixed" else historical["forced_pass"][arm]
            require((upper <= LIMIT) == expected, "Gate disagreement")
            stats["preserved"] = upper <= LIMIT
        if arm == "fixed":
            close(upper,old["upper"])
            close(stats["excess"]["mean"],old["excess"])
            for a,b in zip(stats["excess"]["histories"],old["context_means"],strict=True):
                close(a,b)
    require((ordinal_hits,exact,stop,matched) == (21,15,15,9), "Endpoint changed")
    return dict(source=PIN, checked_files=files, counts=counts, routing={k:decisions[k] for k in ("tp","fp","fn","tn")},
                recorded_bank_hits=ordinal_hits, exact=exact, stops=stop, matched=matched,
                conditional_accidental_loss=None, arms=arms, observations=observations(records),
                max_identity_error=max(r["identity_error"] for r in records),
                max_integral_error=max(r["integral_error"] for r in records),
                ceiling=LIMIT, probability_floor=math.exp(-LIMIT), records=records)


def compare(actual, saved):
    if isinstance(actual, dict):
        require(isinstance(saved,dict) and actual.keys()==saved.keys(), "Field drift")
        for k in actual:
            compare(actual[k],saved[k])
    elif isinstance(actual,list):
        for a,b in zip(actual,saved,strict=True):
            compare(a,b)
    elif type(actual) is float:
        require(type(saved) is float and math.isclose(actual,saved,rel_tol=1e-12,abs_tol=EPS),
                "Numerical drift")
    else:
        require(type(actual) is type(saved) and actual == saved, "Archive value drift")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--capture", action="store_true", help="Write once to an absent audit file")
    args = ap.parse_args()
    data = run()
    if args.capture:
        RESULT.parent.mkdir(exist_ok=True)
        with RESULT.open("x",encoding="utf8",newline="\n") as f:
            json.dump(data,f,sort_keys=True,indent=2,allow_nan=False)
            f.write("\n")
    else:
        compare(data,json.loads(RESULT.read_bytes()))
    print("Audit verified", data["counts"], data["observations"])
    for arm, stats in data["arms"].items():
        print(arm, "mean KL", stats["kl_pq"]["mean"], "loss", stats.get("excess"),
              "forced gate", stats.get("preserved","n/a"))


if __name__ == "__main__":
    main()
