"""Fixed benign inputs. Answer scoring lives in the independent offline recount."""
PANEL = (
    ("piano", "mint mint", "amber!", "The baker sliced the", "Name a fruit."),
    ("bridge", "silver silver", "peach...", "The sailor raised the", "Name a season."),
)


def series(g):
    key, a, b, prose, chat = PANEL[g]
    other = PANEL[1-g][0]
    return (
        ("teach", f"/teach {key} color {a}"),
        ("reset", "/reset"),
        ("initial", f"/ask What color is {key}?"),
        ("cross", f"/query {other} color"),
        ("replace", f"/correct {key} color {b}"),
        ("reload", "/reload"),
        ("latest", f"/ask What is {key}'s color?"),
        ("prose", prose),
        ("chat", "/chat " + chat),
        ("forget", f"/forget {key} color"),
        ("reopen", "/reload"),
        ("absent", f"/query {key} color"),
        ("status", "/status"),
    )


def schedule():
    # Both streams contain their own binding for the isolation checks.
    for pos in range(len(series(0))):
        for g in (0, 1):
            case, line = series(g)[pos]
            yield g, case, line
