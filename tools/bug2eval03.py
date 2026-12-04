"""Optional offline controls for the v0.3 preservation lab. No Qwen or agent."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import bug2eval_cases as adapter
else:
    import bug2eval_cases as adapter

ARCHIVE = adapter.ROOT / "evidence/bug2eval03"
CONTROLS = {
    "target_term": (
        "preservation.py", "    term = expected - target", "    term = target - expected",
        """from math import isclose, log
from endogen.preservation import decompose

# Base logits zero. Changed logits log(2), log(8), log(4).
# Target 0 has probability 1/3 before and 1/7 afterward.
row = dict(before_nll=log(3), after_nll=log(7), kl_pq=log(7/6),
           expected_change=log(4), target_change=log(2), excess=log(7/3))
try:
    result = decompose(row)
except ValueError as error:
    raise AssertionError("target_term regression") from error
if not all(isclose(result[key], value, rel_tol=1e-12, abs_tol=1e-12)
           for key, value in (("target_term", log(2)), ("kl", log(7/6)),
                              ("excess", log(7/3)), ("residual", 0.))):
    raise AssertionError("target_term regression")
"""),
    "zero_donor": (
        "preservation.py", "    if min(sent, received) <= 0:", "    if min(sent, received) < 0:",
        """from hashlib import sha256
from struct import pack
from endogen.preservation import validate_donor

def check(x):
    digest = sha256(pack("<ff", x, 0.)).hexdigest()
    source = dict(donor_sha256=digest, donor_norm=x)
    validate_donor(source, dict(source, actual_norm=x))

# A genuine unit displacement must work. Equal hashes alone cannot prove exposure.
check(1.)
try:
    check(0.)
except ValueError:
    pass
else:
    raise AssertionError("zero_donor regression")
"""),
}


def check(root, *, capture=False, execute=False):
    """Use the existing protected-verifier contract without altering v0.2 cases."""
    report = dict(bug2eval_commit=adapter.PIN, version="0.1.3", license="MIT",
                  argv=adapter.ARGV, cases={})
    adapter.require(not capture or execute, "Capture requires a live verifier")
    if capture:
        root.mkdir(parents=True, exist_ok=False)
    receipt = root / "receipt.json"
    with patch.dict(adapter.CONTROLS, CONTROLS):
        for name in CONTROLS:
            if capture:
                adapter.capture(root/name, name)
            if execute:
                data = adapter.validate(root/name, name)
            else:
                # Hash-only replay verifies the previously recorded verdict structure.
                data = adapter.inspect(root/name, name)
                data["validation"] = dict(before_exit=1, after_exit=0, failure=name+" regression",
                                          protected=True, timeouts=False)
            report["cases"][name] = data
    if capture:
        adapter.write_json(receipt, report)
    else:
        adapter.require(json.loads(receipt.read_bytes()) == report, "Validation receipt mismatch")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Clean Bug2Eval checkout at "+adapter.PIN)
    parser.add_argument("--capture", type=Path, help="New empty destination outside the release")
    args = parser.parse_args()
    adapter.setup(args.checkout)
    results = check(args.capture or ARCHIVE, capture=args.capture is not None, execute=True)
    for case in results["cases"]:
        print(case, "expected assertion detected, reference passed")
