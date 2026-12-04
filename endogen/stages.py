"""Ephemeral console diagnostics. No label, answer selector or stored trace."""
from .engine import Session

STAGES = ("parse", "address", "admission", "retrieval", "expression", "stopping", "fallback")


def unsupported(reason):
    marks = dict.fromkeys(STAGES, "skipped")
    marks["parse"] = "unsupported"
    return dict(status="error", reason=reason, diagnostics=marks)


class Trace:
    def __init__(self):
        self.marks = dict.fromkeys(STAGES, "skipped")
        self.ordinals = []

    def parsed(self, action):
        self.marks["parse"] = action
        if action == "complete":
            self.marks["fallback"] = "ordinary"
        elif action == "query":
            self.marks["fallback"] = "inactive"

    def address(self, member, reason):
        self.marks["address"] = "matched" if member else reason

    def lookup(self, member, reason, confidence, raw):
        self.address(member, reason)
        if member and confidence > 0:
            self.marks.update(admission="accepted", retrieval="solved")
        else:
            self.marks["admission"] = "abstained"
            if reason == "confidence":
                self.marks.update(address="matched", retrieval="low_confidence")

    def emitted(self, p, raw, rt, token, stop, confidence):
        # Called only AFTER native argmax and the structural stop decision.
        # Project the recovered vector alone to locate expression disagreements.
        # This diagnostic has no target, no return value and no effect on logits.
        probe = int(rt.head(raw[None])[0].argmax())
        self.ordinals.append(dict(position=p, norm=float(raw.norm()), confidence=confidence,
                                  bank_top=probe, native_top=token, agree=probe == token, stop=stop))
        self.marks.update(expression="native", stopping="structural" if stop else "continue")

    def finish(self, result):
        status = result["status"]
        if status in ("rejected", "taught", "replaced", "forgotten", "rolled_back"):
            self.marks["admission"] = status
        if status == "completion":
            self.marks["expression"] = "untouched"
            self.marks["stopping"] = "completion_limit_or_end"
        if self.ordinals:
            result["ordinals"] = self.ordinals
        result["diagnostics"] = self.marks
        return result


def execute(session, canonical_line, observe=None):
    """Discard diagnostics after returning one result to the caller."""
    trace = Trace()
    try:
        if isinstance(session, Session):
            result = session.execute(canonical_line, observe=observe, trace=trace)
        else:
            # Observer-compatible standalone fixtures expose the old minimal API.
            result = session.execute(canonical_line, observe=observe)
    except (ValueError, RuntimeError, ArithmeticError, OSError) as exc:
        if isinstance(exc, ValueError) and trace.marks["parse"] == "skipped":
            return unsupported(str(exc))
        return trace.finish(dict(status="error", reason=str(exc)))
    return trace.finish(result)
