"""Hand-authored inputs. No scoring targets or oracle commands at read time."""
BEFORE = (
    ("default", "/scope", "/scope"),
    ("enable", "/scope on", "/scope on"),
    ("teach", "Remember that my favorite snack is rice cakes.",
     "Remember that the venue of project lake is city park."),
    ("other", "Remember that the venue of project oak is library.",
     "Remember that my favorite fruit is peach."),
    ("field", "Remember that the color of project oak is silver.",
     "Remember that the contact of project lake is robin."),
    ("reset", "/reset", "/reset"),
    ("initial", "What is my favorite snack?", "What is the venue of project lake?"),
    ("conditional", "Update my favorite snack to chips if possible.",
     "Update the venue of project lake to maybe school."),
    ("replace", "Correct my favorite snack to apple pie.",
     "Correct the venue of project lake to town hall."),
    ("saved", "/status", "/status"),
)

AFTER = (
    ("restart", "/scope", "/scope"),
    ("optin", "/scope on", "/scope on"),
    ("latest", "What snack do I like best?", "What venue did I choose for project lake?"),
    ("use", "I'm packing lunch. What should I pack for a snack?",
     "I'm drafting an invitation. Where should we meet for project lake?"),
    ("general", "Name one salty snack. One word.", "Name a public venue. One word."),
    ("unclear", "Which one would suit me?", "Where should we meet?"),
    ("cross", "What is the venue of project lake?", "What is my favorite snack?"),
    ("retained", "Where should we meet for project oak?", "Recommend a fruit I might enjoy."),
    ("prose", "/complete The bird built a", "/complete The baker kneaded the"),
    ("forget", "Forget my favorite snack.", "Forget the venue of project lake."),
    ("reload", "/reload", "/reload"),
    ("absent", "Suggest a snack I would like.", "Where should we meet for project lake?"),
    ("sibling", "What color should I use for project oak?", "Who should I contact for project lake?"),
    ("off", "/scope off", "/scope off"),
    ("end", "/status", "/status"),
)


def schedule(phase):
    for case, a, b in {"before": BEFORE, "after": AFTER}[phase]:
        yield 0, case, a
        yield 1, case, b
