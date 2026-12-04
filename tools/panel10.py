"""Three authored synthetic histories. Only the current turn is dispatched."""
BEFORE = (
    ("default", "/scope", "/scope", "/scope"),
    ("enable", "/scope on", "/scope on", "/scope on"),
    ("teach", "Remember that my favorite dessert is pudding.",
     "Remember that the venue of project cedar is office.", "Remember that my favorite game is chess."),
    ("other", "Remember that the venue of project pine is gallery.",
     "Remember that my favorite drink is coffee.", "Remember that the venue of project river is museum."),
    ("field", "Remember that the color of project pine is orange.",
     "Remember that the contact of project cedar is rose.", "Remember that the contact of project river is sam."),
    ("conflict", "Remember that my favorite dessert is cake.",
     "Remember that the venue of project cedar is hotel.", "Remember that my favorite game is golf."),
    ("conditional", "Correct my favorite dessert to pie I think.",
     "Correct the venue of project cedar to apparently school.", "Update my favorite game to cards I guess."),
    ("reset", "/reset", "/reset", "/reset"),
    ("initial", "Which dessert do I usually pick?", "Where is the meeting for project cedar?",
     "Which game do I usually choose?"),
    ("replace", "Update my favorite dessert to apple tart.",
     "Correct the venue of project cedar to main hall.", "Correct my favorite game to table tennis."),
    ("saved", "/status", "/status", "/status"),
)

AFTER = (
    ("restart", "/scope", "/scope", "/scope"),
    ("optin", "/scope on", "/scope on", "/scope on"),
    ("latest", "Remind me of my favorite dessert.", "Remind me of the venue for project cedar.",
     "What game do I like best?"),
    ("use", "I am ordering dessert. What would you suggest for me?",
     "I am sending invitations for project cedar. Which venue should I list?", "Which game would suit me?"),
    ("general", "Name a cold dessert. One word.", "Name a concert venue. One word.",
     "Name a board game. One word."),
    ("unclear", "What should I pick for it?", "Which venue should I list?", "Which game do I prefer or own?"),
    ("cross", "What is the venue of project cedar?", "What is my favorite game?", "What is my favorite dessert?"),
    ("retained", "Where should we meet for project pine?", "Suggest a drink I would like.",
     "Where should we meet for project river?"),
    ("prose", "/complete The cat drank the", "/complete The chef sliced the", "/complete The painter dipped the"),
    ("forget", "Forget my favorite dessert.", "Forget the venue of project cedar.", "Forget my favorite game."),
    ("reload", "/reload", "/reload", "/reload"),
    ("absent", "Suggest a dessert I might enjoy.", "Where should we meet for project cedar?",
     "Recommend a game I would like."),
    ("sibling", "What color should I use for project pine?", "Who should I contact for project cedar?",
     "Who should I contact for project river?"),
    ("off", "/scope off", "/scope off", "/scope off"),
    ("end", "/status", "/status", "/status"),
)


def schedule(phase):
    for case, *lines in {"before": BEFORE, "after": AFTER}[phase]:
        for g,line in enumerate(lines):
            yield g,case,line
