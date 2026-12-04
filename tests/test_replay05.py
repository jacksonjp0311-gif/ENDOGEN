"""Synthetic traces only. No model, smoke outputs or precision replay required."""
from copy import deepcopy
import unittest

from tools.panel05 import PANEL, form, sequence
from tools.replay05 import diagnostic_counts, operation, ordinals, recall, streams


def trace(parse, **updates):
    fields = dict.fromkeys(("address", "admission", "retrieval", "expression", "stopping", "fallback"),
                           "skipped")
    return dict(fields, parse=parse, **updates)


def known_read():
    key, token, answer, target = PANEL[0][0]
    live = dict(status="answer", active=True, text=answer, tokens=list(target),
                steps=[dict(stop=bool(i), confidence=.3) for i in range(2)])
    baseline = deepcopy(live)
    live["diagnostics"] = trace("query", address="matched", admission="accepted",
                                retrieval="solved", expression="native", stopping="structural",
                                fallback="inactive")
    live["ordinals"] = [dict(position=i, native_top=y, bank_top=y+i, stop=bool(i),
                             agree=not i, norm=.1, confidence=.3) for i, y in enumerate(target)]
    return dict(group=0, case="initial", kind="recall", reply=live, baseline=baseline,
                controls=dict(untouched=[44]*4, raw=[11,12], B_gate=list(target)),
                original=["A","B"], donors=["A","B"], query=[6171, token, 2002, 1829, 869],
                line=form(key, False), canonical=f"/query {key} color")


def transitions():
    """Two dummy state histories. Reopen after each reset, roll back to pre-revision bytes."""
    rows = []
    for g in (0, 1):
        facts, state = 0, "0"*64
        for i, (status, label) in enumerate(sequence(g)):
            if status == "open":
                rows.append(dict(kind=status, group=g, state=state))
                continue
            reply = dict(status=status)
            row = dict(group=g, kind="op", before=state, reply=reply, line=label)
            if status in ("recall", "chat", "prose"):
                row.update(kind=status, case=label, mid=state)
                if status != "recall":
                    reply.update(status="completion",
                                 diagnostics=trace("complete", expression="untouched",
                                                   stopping="completion_limit_or_end", fallback="ordinary"))
            elif status in ("taught", "replaced", "forgotten"):
                if status == "replaced":
                    prior = state
                state = f"{g*100+i:064x}"
                if status == "taught":
                    facts += 1
                elif status == "forgotten":
                    facts -= 1
                action = {1:"teach", 2:"teach", 13:"replace", 26:"forget"}[i]
                reply["diagnostics"] = trace(action, admission=status,
                                             address="missing" if action == "teach" else "matched")
            elif status == "rolled_back":
                state = prior
                reply["diagnostics"] = trace("rollback", admission=status)
            elif status == "ok":
                reply.update(capacity=61, state_bytes=515684, disk_bytes=1031449 if facts == 2 else 515765,
                             quarantined=0, diagnostics=trace("status"))
            elif status == "context_reset":
                reply["diagnostics"] = trace("reset")
            elif status == "abstain":
                reply.update(reason="missing", active=False, tokens=[],
                             diagnostics=trace("query", address="missing", admission="abstained",
                                               fallback="inactive"))
            elif status == "rejected":
                duplicate = i == 6
                reply.update(reason="exists" if duplicate else "missing",
                             diagnostics=trace("teach" if duplicate else "replace", admission=status,
                                               address="matched" if duplicate else "missing"))
            elif status == "error":
                reply["diagnostics"] = trace("ambiguous" if i == 8 else "unsupported")
            reply.update(facts=facts, slots=facts*2)
            rows.append(dict(row, after=state))
    return rows


class Replay05(unittest.TestCase):
    def test_bank_probe_disagreement_does_not_change_native_success(self):
        row = known_read()
        marked = recall([row])
        self.assertTrue(all(marked[0][k] for k in ("exact", "stop", "paired", "previous")))
        counts = diagnostic_counts([row], marked)
        self.assertEqual((counts["bank_hits"], counts["native_hits"], counts["disagreements"]), (1,2,1))
        self.assertEqual(counts["categories"], {"matched":1, "native_recovery":1})
        row["original"][0] = "different"
        self.assertFalse(recall([row])[0]["paired"])

    def test_offline_misses_are_distinct(self):
        for delta, category in ((0, "expression_miss"), (1, "shared_miss"), (2, "distinct_misses")):
            row = known_read()
            live = row["reply"]
            live["tokens"][0] += 1
            y = live["tokens"][0]
            live["ordinals"][0].update(native_top=y, bank_top=y-1+delta, agree=delta == 1)
            mark = recall([row])[0]
            self.assertFalse(mark["exact"])
            self.assertEqual(mark["ordinals"][0]["category"], category)

    def test_tampered_ordinal_receipts(self):
        for field, value in (("native_top", 9), ("agree", False), ("norm", float("inf")),
                             ("confidence", 0), ("position", 1), ("stop", True), ("bank_top", -1)):
            live = known_read()["reply"]
            live["ordinals"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                ordinals(live, live["tokens"])

    def test_rollback_reload_and_rejection_integrity(self):
        rows = transitions()
        streams(rows)
        for i, field in ((4, "state"), (9, "after"), (16, "mid"), (18, "after"), (29, "before")):
            bad = deepcopy(rows)
            bad[i][field] = "f"*64
            with self.subTest(index=i), self.assertRaises(ValueError):
                streams(bad)

    def test_unsupported_and_ambiguous_are_separate(self):
        row = transitions()[8]
        row["reply"]["diagnostics"]["parse"] = "unsupported"
        with self.assertRaises(ValueError):
            operation(row["reply"], "error", row["line"])


if __name__ == "__main__":
    unittest.main()
