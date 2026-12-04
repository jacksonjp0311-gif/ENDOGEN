"""Volatile checks around the pinned session. No saved text or learned parameters."""
import math

import torch

from .bank import MAX_LENGTH, OUTPUT
from .engine import Session as ReferenceSession
from .state import locate


class _Binding:
    """One disposable read snapshot. Keep the original stopping API intact."""

    def __init__(self, q, parts):
        self.q = q
        self.parts = parts

    def read(self, q, p):
        if q != self.q or not 0 <= p <= len(self.parts):
            raise ValueError("Read escaped its validated binding")
        if p == len(self.parts):
            return None, 0., -3., False, "missing"
        return self.parts[p]


def _binding(memory, q):
    """Never interpret a failed later solve as a shorter enrolled record."""
    loc = locate(q, memory.markers, True)
    if loc is None or not memory._valid():
        return None, "invalid_state"
    tag, _, _ = memory._features(q, loc)
    slots = memory.bank.ordinals[memory.bank.tags == tag].tolist()
    if slots != list(range(len(slots))) or len(slots) > MAX_LENGTH:
        return None, "inconsistent_order"
    if not slots:
        return None, "missing"
    parts = []
    for pos in slots:
        item = memory.read(q, pos)
        raw, end, confidence, member, reason = item
        if not member or reason != "ok":
            return None, reason if reason not in ("missing", "ok") else "incomplete_binding"
        if (raw.shape != (OUTPUT-1,) or not torch.isfinite(raw).all()
                or not math.isfinite(end) or not math.isfinite(confidence)
                or confidence <= 0 or not 0 < float(raw.norm()) < math.inf):
            return None, "invalid_retrieval"
        parts.append(item)
    return _Binding(q, parts), "ok"


class Session(ReferenceSession):
    """Same engine, transaction and native reader. Release only complete responses."""

    @torch.no_grad()
    def _recall(self, memory, q, observe, trace=None):
        binding, reason = _binding(memory, q)
        if binding is None:
            if trace is not None:
                trace.lookup(False, reason, 0., None)
            return dict(status="abstain", reason=reason, active=False, tokens=[],
                        validation="unavailable" if reason == "missing" else "blocked")
        frames = []

        def collect(p, h, delta, logits):
            if (p != len(frames) or not all(torch.isfinite(x).all() for x in (h,delta,logits))
                    or not 0 < float(delta.norm()) < math.inf):
                raise ArithmeticError("Invalid memory response withheld")
            frames.append((p,h,delta,logits))

        # Buffer diagnostics as well as output until every ordinal has passed.
        from .stages import Trace
        pending = Trace()
        pending.parsed("query")
        answer = super()._recall(binding, q, collect, pending)
        count = len(binding.parts)
        if (len(frames) != count or len(answer["tokens"]) != count
                or [x["stop"] for x in answer["steps"]] != [False]*(count-1)+[True]
                or not all(math.isfinite(x["gain"]) for x in answer["steps"])):
            raise ArithmeticError("Incomplete memory response withheld")
        if trace is not None:
            trace.marks.update(pending.marks)
            trace.ordinals.extend(pending.ordinals)
        if observe is not None:
            for frame in frames:
                observe(*frame)
        answer["validation"] = "verified"
        return answer


def explain(result):
    """Derive an auditable reason from the actual path. No second routing decision."""
    marks = result.get("diagnostics", dict(parse="unknown",retrieval="skipped"))
    action = marks["parse"]
    status = result["status"]
    auth = "none"
    relevance = "not_requested"
    validation = result.get("validation", "skipped")
    if action in ("teach","forget","replace","rollback"):
        auth = "explicit_change"
    elif action == "query":
        auth = "read_only"
        relevance = result.get("intent","direct")
    if status == "answer":
        reason = "saved_" + relevance
        validation = result.get("validation", "reference")
    elif status == "completion":
        relevance = "bypass"
        reason = "independent_chat" if action == "chat" else "ordinary_completion"
    elif status == "abstain":
        reason = result["reason"]
    elif status == "rejected":
        reason = result["reason"]
        validation = "rejected"
    elif status == "error":
        reason = {"ambiguous":"clarification_required", "unsupported":"invalid_request",
                  "incomplete":"incomplete_request"}.get(action, "operation_failed")
        if action == "query":
            validation = "blocked"
    else:
        reason = status
    result["lifecycle"] = dict(authorization=auth, relevance=relevance, retrieval=marks["retrieval"],
                               validation=validation, response=status, reason=reason)
    return result
