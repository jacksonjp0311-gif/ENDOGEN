"""Offline checks for synthetic preservation receipts. No model or state access."""
from math import isclose, isfinite
import re


def number(row, field):
    value = row.get(field)
    if type(value) not in (float, int) or not isfinite(value):
        raise ValueError("Invalid numeric field " + field)
    return value


def decompose(row):
    """Check the base-to-changed KL orientation and signed target correction."""
    expected = number(row, "expected_change")
    target = number(row, "target_change")
    term = expected - target
    kl = number(row, "kl_pq")
    before = number(row, "before_nll")
    after = number(row, "after_nll")
    excess = after - before
    residual = excess - kl - term
    if min(before, after, kl) < -1e-10 or abs(residual) > 1e-10:
        raise ValueError("Invalid loss decomposition")
    if abs(number(row, "excess") - excess) > 1e-10:
        raise ValueError("Reported loss change disagrees with NLLs")
    return dict(target_term=term, excess=excess, kl=kl, residual=residual)


def validate_donor(source, recipient, prefix=""):
    """Check the matched source hash and independently measured nonzero norm."""
    digest = source.get(prefix + "donor_sha256")
    if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid donor digest")
    if recipient.get(prefix + "donor_sha256") != digest:
        raise ValueError("Donor mismatch")
    sent = number(source, prefix + "donor_norm")
    received = number(recipient, prefix + "actual_norm")
    if min(sent, received) <= 0:
        raise ValueError("Forced donor must be active")
    if sent != number(recipient, prefix + "donor_norm") or not isclose(
        sent, received, rel_tol=0.001
    ):
        raise ValueError("Donor norm mismatch")
