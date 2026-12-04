"""Preregistered inputs. The live console never sees a scoring target."""
PANEL = (
    ("grass", "gold gold", "violet!", "She poured tea into the",
     "What color is grass? One word.", "Name one month."),
    ("snow", "blue blue", "orange...", "He opened the old",
     "In one word, what color is snow?", "Give one weekday."),
)


def series(g):
    key, first, replacement, prose, related, unrelated = PANEL[g]
    other = PANEL[1-g][0]
    a = f"/ask Can you tell me the color of {key}?"
    b = f"/ask What's the color of {key}?"
    return (
        ("teach", f"/teach {key} color {first}"),
        ("reset", "/reset"),
        ("ambiguous", f"/ask What color is {key}, {other}?"),
        ("incomplete", f"/revise {key} color ="),
        ("initial", b if g else a),
        ("cross", f"/query {other} color"),
        ("replace", f"/revise {key} color = {replacement}"),
        ("reload", "/reload"),
        ("latest", a if g else b),
        ("prose", prose),
        ("related", "/chat " + related),
        ("unrelated", "/chat " + unrelated),
        ("forget", f"/forget {key} color"),
        ("reopen", "/reload"),
        ("absent", f"/query {key} color"),
        ("status", "/status"),
    )


def schedule():
    for i in range(len(series(0))):
        for g in (0, 1):
            yield g, *series(g)[i]
