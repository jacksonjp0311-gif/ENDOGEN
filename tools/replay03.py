"""Verify the v0.3.0 HOLD offline, including its compact and full-vector evidence."""
import argparse
from hashlib import sha256
import io
import math
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.lab03 import ROOT, PRIOR, HERE, analyze, check
from tools.replay import recount as first_recount
from tools.review03 import report

FIRST = "dc584baadf7867c7fe23969d795214a2300a5b13"
REFERENCE = "6df8dbea995d83bb3fe3712811dc75082a767eea"
FREEZE = "4685633ea50244e495684a01a1aeef7e6874dd70"


def git(*args, data=None):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], input=data)


def historical_manifest(commit, manifest):
    pinned = git("show", commit + ":" + manifest)
    check(pinned == (ROOT / manifest).read_bytes(), "Prior manifest drift")
    entries = json.loads(pinned)
    queries = "".join(commit + ":" + f + "\n" for f in entries)
    stream = io.BytesIO(git("cat-file", "--batch", data=queries.encode()))
    for path, digest in entries.items():
        header = stream.readline().split()
        check(len(header) == 3 and header[1] == b"blob", "Missing historical object")
        data = stream.read(int(header[2]))
        check(stream.read(1) == b"\n" and sha256(data).hexdigest() == digest, "Git drift " + path)
        if path.startswith("evidence/") or (path.startswith("endogen/") and
                path != "endogen/__init__.py" and commit == REFERENCE):
            check(data == (ROOT / path).read_bytes(), "Changed reference " + path)


def history():
    historical_manifest(FIRST, "evidence/sha256.json")
    historical_manifest(REFERENCE, "evidence/v0.2.0/sha256.json")
    check(git("rev-parse", FREEZE + "^").decode().strip() == REFERENCE, "Unexpected freeze parent")
    git("merge-base", "--is-ancestor", FREEZE, "HEAD")
    check(not git("diff", "--name-only", FREEZE, "--", "tools/lab03.py", "tools/smoke03.py",
                  "docs/SMOKE03.md", "endogen/preservation.py", "tools/bug2eval03.py",
                  "tools/smoke02.py", "tools/smoke.py", "tools/replay02.py",
                  "tests/test_preservation03.py", "tests/test_smoke03.py", "tests/test_bug2eval03.py",
                  "evidence/bug2eval03"), "Changed frozen files")


def comparable(a, b):
    """Permit float64 library roundoff in offline recounts."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(comparable(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(
            comparable(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, float):
        return isinstance(b, (float, int)) and math.isclose(a, b, rel_tol=0, abs_tol=1e-11)
    return a == b


def verify():
    manifest = json.loads((HERE / "sha256.json").read_bytes())
    for path, digest in manifest.items():
        target = (ROOT / path).resolve()
        check(target.is_relative_to(ROOT) and sha256(target.read_bytes()).hexdigest() == digest,
              "Changed release artifact " + path)
    check(first_recount(ROOT / "evidence/smoke") == json.loads((ROOT / "evidence/summary.json").read_bytes()),
          "v0.1 recount drift")
    archived = analyze(PRIOR, archived=True)
    check(json.loads(json.dumps(archived["counts"])) == json.loads((PRIOR / "summary.json").read_bytes()),
          "v0.2 recount drift")
    result = report(HERE)
    check(comparable(json.loads(json.dumps(result)), json.loads((HERE / "summary.json").read_bytes())),
          "v0.3 recount drift")
    check(not result["functional_pass"] and result["release"] == result["scientific"] == "HOLD", "Review decision")
    records = list(map(json.loads, (HERE / "trace.jsonl").read_bytes().splitlines()))
    used = set()
    for row in records:
        if row["kind"] == "prose":
            used.update(row["vectors"].values())
            for probe in row["second"]:
                used.update([probe["donor_sha256"], probe["logits"]])
    check({x.name for x in (HERE / "vectors").iterdir()} == {key+".f32.gz" for key in used},
          "Unexpected or missing vector files")
    print("Verified both releases, the held candidate and", len(used), "distinct vectors.")
    print("Reproduced functional rejection | release HOLD | scientific qualification HOLD")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="Check both prior commits and the freeze in Git")
    if parser.parse_args().history:
        history()
    verify()
