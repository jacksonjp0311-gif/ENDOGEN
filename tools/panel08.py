"""Fresh synthetic cases. Only the offline scorer knows target token IDs."""
PANEL = (
    dict(address="favorite drink", teach="Remember that my favorite drink is green tea.",
         conflict="Remember that my favorite drink is soda.", initial="What is my favorite drink?",
         ambiguous="What is my favorite?", replace="Update my favorite drink to lemon tea.",
         latest="Which drink do I prefer?", related="Name a hot drink. One word.",
         forget="Forget my favorite drink.", unrelated="Name one musical instrument.",
         prose="The dog chased the"),
    dict(address="sky color", teach="Remember that the color of project sky is red red.",
         conflict="Remember that the color of project sky is pink.", initial="What is the color of project sky?",
         ambiguous="What is its color?", replace="Update the color of project sky to purple!",
         latest="What color did I save for project sky?", related="What color is the daytime sky? One word.",
         forget="Forget the color of project sky.", unrelated="Name one planet.",
         prose="The gardener watered the"),
)


def series(g):
    row, other = PANEL[g], PANEL[1-g]
    return (
        ("default", "/scope"), ("enable", "/scope on"),
        ("teach", row["teach"]), ("conflict", row["conflict"]),
        ("reset", "/reset"), ("check", "/scope"),
        ("initial", row["initial"]), ("ambiguous", row["ambiguous"]),
        ("cross", other["latest"]), ("replace", row["replace"]),
        ("reset_again", "/reset"),
        # Reopen a new session and verify that opt-in is not persisted.
        ("new_session", "/scope"), ("reenable", "/scope on"),
        ("latest", row["latest"]), ("prose", "/complete "+row["prose"]),
        ("related", row["related"]),
        ("forget", row["forget"]), ("reload", "/reload"),
        ("absent", row["initial"]), ("disable", "/scope off"),
        ("unrelated", "/chat "+row["unrelated"]), ("status", "/status"),
    )


def schedule():
    for i in range(len(series(0))):
        for g in (0,1):
            yield g, *series(g)[i]
