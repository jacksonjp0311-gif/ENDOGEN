"""Independent tokenizer-header preflight. This module is never imported in live inference."""
# Keys and targets include a leading space. Scores are token exact.
PANEL = (
    (("maple", 52556, "pink pink", [17676, 17676]), ("pearl", 67264, "red!", [2438, 0]),
     ("maple", 52556, "brown;", [13477, 26])),
    (("candle", 36549, "gray gray", [17024, 17024]), ("harbor", 54517, "black...", [3565, 1076]),
     ("candle", 36549, "violet!", [76990, 0])),
)
PROMPTS = (("A wooden clock hung on the", 6784), ("The little boat sailed across the", 21128),
           ("The baker placed the bread on a", 33540), ("A silver spoon rested beside the", 10212))
CASES = ("initial", "other", "latest", "retained")


def form(name, alternative, relation="color"):
    if alternative:
        return f"/ask Which {relation} does {name} have?"
    return f"/ask What is the {relation} of {name}?"


def sequence(g):
    """Expected order on a single independent temporary stream."""
    (k, _, a, _), (u, _, b, _), (_, _, c, _) = PANEL[g]
    return [
        ("open", ""), ("taught", f"/teach {k} color {a}"), ("taught", f"/teach {u} color {b}"),
        ("context_reset", "/reset"), ("open", ""), ("ok", "/status"),
        ("rejected", f"/teach {k} color {b}"), ("error", form(k, False)+" extra"),
        ("recall", "initial"), ("recall", "other"), ("replaced", f"/replace {k} color {c}"),
        ("context_reset", "/reset"), ("open", ""), ("recall", "latest"), ("recall", "retained"),
        ("rolled_back", "/rollback"), ("abstain", form("tower", False)),
        ("abstain", form(k, True, "size")), ("abstain", form(PANEL[1-g][1][0], False)),
        ("prose", 0), ("prose", 1), ("open", ""), ("chat", form(k, g)[5:]),
        ("forgotten", f"/forget {k} color"), ("open", ""), ("abstain", form(k, True)),
        ("ok", "/status"),
    ]
