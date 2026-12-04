"""Three authored synthetic histories. Only the current turn is dispatched."""
BEFORE = (
    ("default", "/scope", "/scope", "/scope"),
    ("enable", "/scope on", "/scope on", "/scope on"),
    ("teach", "Remember that my favorite meal is soup.",
     "Remember that the venue of project stone is school.", "Remember that my favorite movie is cars."),
    ("other", "Remember that the venue of project cloud is garden.",
     "Remember that my favorite tea is mint.", "Remember that the venue of project sun is studio."),
    ("field", "Remember that the color of project cloud is yellow.",
     "Remember that the contact of project stone is jane.", "Remember that the contact of project sun is ben."),
    ("conflict", "Remember that my favorite meal is cheese.",
     "Remember that the venue of project stone is library.", "Remember that my favorite movie is up."),
    ("conditional", "Correct my favorite meal to pasta I reckon.",
     "Correct the venue of project stone to likely park.", "Update my favorite movie to heat I presume."),
    ("reset", "/reset", "/reset", "/reset"),
    ("initial", "Which meal do I usually pick?", "Where is the meeting for project stone?",
     "Which movie do I usually choose?"),
    ("replace", "Update my favorite meal to fresh bread.",
     "Correct the venue of project stone to concert hall.", "Correct my favorite movie to star wars."),
    ("saved", "/status", "/status", "/status"),
)

AFTER = (
    ("restart", "/scope", "/scope", "/scope"),
    ("optin", "/scope on", "/scope on", "/scope on"),
    ("latest", "Remind me of my favorite meal.", "Remind me of the venue for project stone.",
     "What movie do I like best?"),
    ("use", "I am ordering a meal. What would you recommend for me?",
     "I'm sending invitations for project stone. Which venue should I list?", "Recommend a movie I might enjoy."),
    ("general", "Name a hot meal. One word.", "Name a wedding venue. One word.",
     "Name a comedy movie. One word."),
    ("unclear", "What should I do with it?", "Which contact should I list?", "Which movie do I prefer or own?"),
    ("cross", "What is the venue of project stone?", "What is my favorite movie?", "What is my favorite meal?"),
    ("retained", "Where should we meet for project cloud?", "Suggest a tea I would like.",
     "Where should we meet for project sun?"),
    ("prose", "/complete The pilot flew the", "/complete The camper lit the", "/complete The tailor cut the"),
    ("forget", "Forget my favorite meal.", "Forget the venue of project stone.", "Forget my favorite movie."),
    ("reload", "/reload", "/reload", "/reload"),
    ("absent", "Suggest a meal I might enjoy.", "Where should we meet for project stone?",
     "Recommend a movie I would like."),
    ("sibling", "What color should I use for project cloud?", "Who should I contact for project stone?",
     "Who should I contact for project sun?"),
    ("off", "/scope off", "/scope off", "/scope off"),
    ("end", "/status", "/status", "/status"),
)


def schedule(phase):
    for case, *lines in {"before": BEFORE, "after": AFTER}[phase]:
        for g,line in enumerate(lines):
            yield g,case,line
