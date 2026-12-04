"""Hand-authored routing fixtures. Pure data expansion, with no runtime imports.

Each row specifies the project, two project facts, a preference, a replacement,
a rival value held in another stream, and an independently written ordinary turn.
The expected symbolic transitions below are authored alongside the stories.
"""
from dataclasses import dataclass


# Project, venue, companion field value, preference, new primary, rival, ordinary turn
_STORIES = {
    "venue": (
        ("fern", "pottery room", "juniper", "oolong", "winter garden", "loft", "Name a venue suitable for a small recital."),
        ("moss", "clock tower", "dove", "limeade", "lower hall", "courtyard", "How does a venue handle heavy rain?"),
        ("wren", "old station", "plum", "iced cocoa", "cafe", "music room", "Give two examples of an outdoor venue."),
        ("frost", "market square", "cherry", "berry soda", "ice rink", "tent", "How many syllables are in venue?"),
        ("cloud", "garden shed", "pippin", "soda water", "north lawn", "bakery", "Does a concert venue need a stage?"),
        ("beacon", "dock", "hazel", "root beer", "opera house", "pool", "Describe a quiet venue for a poetry reading."),
        ("linen", "east wing", "olive", "fruit punch", "hall B", "art room", "Give a synonym for venue."),
        ("quartz", "clay studio", "wisp", "green juice", "annex", "atrium", "What does venue mean in a playbill?"),
        ("trail", "seed library", "birch", "ginger tea", "map room", "lounge", "Name a common venue for an art fair."),
        ("sunrise", "hillside", "poppy", "apple soda", "bird hide", "tea room", "Give a one-line description of a mountain venue."),
    ),
    "contact": (
        ("harbor", "quay", "birch", "peach jam", "goose", "ash", "How does a point of contact help a team?"),
        ("flint", "stone barn", "kite", "apple crisps", "opal", "rust", "Give a synonym for contact as a noun."),
        ("shell", "aquarium", "pike", "oat bar", "sunny", "leaf", "Explain the phrase first contact in fiction."),
        ("grove", "field house", "lark", "raisins", "fern", "gull", "Is contact a noun or a verb?"),
        ("coral", "tide room", "cove", "trail mix", "basil", "elm", "Write a sample heading for a blank contact card."),
        ("rainbow", "green room", "teal", "corn chips", "coral", "wax", "What is a contact sheet in photography?"),
        ("orbit", "observatory", "star", "popcorn", "luna", "aster", "Explain contact in a team sport."),
        ("groove", "record shop", "echo", "plums", "jazz", "ash", "Why is eye contact useful in a speech?"),
        ("pearl", "ferry", "onyx", "toast", "mica", "coal", "Give a sentence using the word contact."),
        ("sail", "canal", "reed", "figs", "skipper", "yarn", "Define physical contact using a ball and a wall."),
    ),
    "color": (
        ("pear", "orchard", "moss", "poetry", "warm yellow", "indigo", "Describe the color of a ripe banana."),
        ("ink", "print room", "clay", "almanac", "cobalt", "aqua", "How is color added to glass?"),
        ("chime", "bell tower", "copper", "songbook", "deep red", "ivory", "What color is a clear midday sky?"),
        ("maple", "sugar shack", "russet", "myths", "ruby", "sand", "Give an example of a cool color."),
        ("canopy", "tree house", "pine", "fables", "cream", "silver", "Which color is opposite red on a traditional color wheel?"),
        ("alpine", "ski lodge", "snow white", "atlas", "slate", "carmine", "How does color affect mood in a painting?"),
        ("chess", "club room", "ebony", "puzzles", "pale gray", "rose", "Give one word for a reddish brown color."),
        ("velvet", "theater", "plum", "sonnets", "dark blue", "scarlet", "Explain color temperature in photography."),
        ("cinder", "kiln", "brick red", "legends", "ash gray", "amber", "Is black a color in additive light mixing?"),
        ("lily", "pond", "lilac", "botany", "gold", "lavender", "Name the color between blue and violet in a rainbow."),
    ),
    "drink": (
        ("wheat", "mill", "gold", "cold brew", "iced mint tea", "cider", "Name a caffeine-free drink for a picnic."),
        ("dawn", "sun deck", "pale pink", "melon juice", "tea", "mango juice", "Give an example of a drink served warm."),
        ("brick", "food hall", "carmine", "berry shake", "lemon soda", "punch", "Why can a cold drink leave water on a glass?"),
        ("starlight", "porch", "night blue", "peach tea", "cocoa!", "tonic", "Describe a fizzy drink in five words."),
        ("mirror", "ballroom", "silver", "cherry juice", "mint water", "latte", "Name a drink made from roasted beans."),
        ("otter", "bridge", "brown", "black tea", "vanilla milk", "espresso", "Give a short definition of a soft drink."),
        ("blossom", "rose garden", "pink", "floral tea", "plum soda", "oolong", "Which drink is traditionally brewed from leaves?"),
        ("sunbeam", "roof deck", "cream", "lemonade", "pear juice", "tea", "How can ice change the taste of a drink?"),
        ("stream", "pavilion", "turquoise", "spring water", "orange juice", "milk", "Suggest a drink for a fictional robot cafe menu."),
        ("cherry", "pie shop", "red", "vanilla shake", "ginger ale", "fruit tea", "Give a drink name beginning with L."),
    ),
    "snack": (
        ("acorn", "woods", "tan", "pine nuts", "rice crackers", "muffin", "Name a crunchy snack made from corn."),
        ("breeze", "picnic shelter", "aqua", "sliced pear", "almond bar", "apple", "What is a common snack at a cinema?"),
        ("comedy", "small stage", "lime", "crackers", "grapes", "sunflower seeds", "Describe a snack in a comedy scene."),
        ("marble", "museum wing", "ivory", "pretzel", "pear slices", "cheese", "Can a snack be sweet and salty?"),
        ("reed", "boardwalk", "olive", "banana chips", "scones", "fruit cup", "Give a two-word name for a frozen snack."),
        ("copper", "craft room", "rust", "oat bites", "cinnamon roll", "toast", "Invent a rhyming snack slogan."),
        ("pulse", "drum studio", "purple", "peanuts", "apple apple", "berries", "Give one example of a bite-sized snack."),
        ("honey", "apiary", "amber", "pear chips", "olive bread", "bagel", "How does snack packaging keep chips crisp?"),
        ("sunset", "hilltop", "peach", "fig bar", "walnuts", "yogurt", "Name a snack made from dried fruit."),
        ("garden", "greenhouse", "mint", "oat cake", "carrot sticks", "bread", "Give a simple example of a garden snack."),
    ),
    "book": (
        ("atlas", "reading room", "green", "Moon Map", "Sand Atlas", "Voyage", "What is the spine of a book?"),
        ("paper", "archive", "white", "Tiny Songs", "Wax Moon", "Water", "Name a common book binding technique."),
        ("bamboo", "shady path", "jade", "Fern Tales", "River Echo", "Poems", "How is a book index organized?"),
        ("volcano", "science center", "scarlet", "Stone Trail", "Lava Light", "Roads", "What does a book editor do?"),
        ("ribbon", "box office", "violet", "Blue Thread", "Gold Leaf", "Pages", "Describe a decorative book cover."),
        ("lagoon", "jetty", "cyan", "Sail Away", "Ocean Song", "Tides", "What makes a book a travel guide?"),
        ("canyon", "west terrace", "orange", "Red Sand", "Cloud Path", "Caves", "Explain a book dedication."),
        ("orchid", "glass house", "lavender", "Wild Bloom", "Blue Garden", "Seeds", "Give a title for a picture book about flowers."),
        ("snow", "cabin", "white", "Mountain Air", "Ice Cave", "Tracks", "Define a book chapter in plain English."),
        ("drift", "east beach", "blue", "Sand Castle", "Wave Watch", "Sky", "How is a book different from a magazine?"),
    ),
}


@dataclass(frozen=True)
class Fact:
    subject: str
    address: str
    direct: str
    use: str
    original: str


def _facts(family, name, venue, companion, preference, i):
    field = {"venue":"drink", "contact":"snack", "color":"book"}.get(family, family)
    personal = Fact(f"my favorite {field}", f"favorite {field}",
                    f"What {field} do I like best?",
                    f"Suggest a {field} I would like.", preference)
    place = Fact(f"the venue of project {name}", f"{name} venue",
                 (f"Where is the meeting for project {name}?",
                  f"Remind me of the venue for project {name}.")[i % 2],
                 (f"Where should we meet for project {name}?",
                  f"I am sending invitations for project {name}. Which venue should I list?")[i % 2], venue)
    if family in ("contact", "venue"):
        second = Fact(f"the contact of project {name}", f"{name} contact",
                      f"Tell me the contact for project {name}.",
                      f"Who should I contact for project {name}?", companion)
    else:
        second = Fact(f"the color of project {name}", f"{name} color",
                      f"What color did I save for project {name}?",
                      (f"What color should I use for project {name}?",
                       f"I need a color for project {name}. What should I use?")[i % 2], companion)
    if family == "venue":
        return place, second, personal
    if family in ("contact","color"):
        return second, personal, place
    return personal, place, second


def _story(family, i, data):
    name, venue, companion, preference, revised, rival, ordinary = data
    main, kept, extra = _facts(family,name,venue,companion,preference,i)
    turns = []

    def add(stream, line, command, outcome, value=None, role=None):
        turns.append(dict(stream=stream,line=line,command=command,outcome=outcome,value=value,role=role))

    def teach(stream, fact, value, duplicate=False):
        add(stream,f"Remember that {fact.subject} is {value}.",
            f"/teach {fact.address} {value}", "exists" if duplicate else "taught")

    def read(stream, fact, answer, contextual=False):
        add(stream, fact.use if contextual else fact.direct, f"/query {fact.address}",
            "missing" if answer is None else "hit", answer, "contextual" if contextual else "direct")

    # The two streams start independently. B must first miss A's primary address,
    # then bind that exact address to a different value for a positive isolation test.
    for stream in ("ab" if i % 2 else "ba"):
        add(stream,"/scope on","/scope on","enabled")
    facts = (main,kept,extra)
    for pos in ((0,1,2),(2,0,1),(1,2,0),(0,2,1),(1,0,2),(2,1,0))[i % 6]:
        teach("a",facts[pos],facts[pos].original)
    read("b",main,None, i % 2 == 0)
    teach("b",main,rival)
    if i % 2:
        read("b",main,rival,True)
    teach("a",main,rival,duplicate=True)
    ambiguity = ("Where should we meet?", "What is its color?")[(i // 2) % 2]
    if i % 2 == 0:
        add("a",ambiguity,"clarify","clarify")
    read("a",main,main.original)
    if i % 3 == 0:
        add("a",ordinary,"/chat "+ordinary,"chat")
    read("a",main,main.original,True)
    if i % 2:
        add("a",ambiguity,"clarify","clarify")
    verb = "Correct" if i % 2 else "Update"
    period = "" if revised.endswith("!") else "."
    add("a", f"{verb} {main.subject} to {revised}{period}",
        f"/replace {main.address} {revised}", "replaced")
    if i % 3 == 1:
        add("a",ordinary,"/chat "+ordinary,"chat")
    read("a",main,revised,True)
    read("b",main,rival)
    read("a",kept,kept.original, i % 2 == 0)
    if i % 3 == 2:
        add("a",ordinary,"/chat "+ordinary,"chat")
    if i % 2 == 0:
        read("a",main,revised)
    add("a",f"Forget {main.subject}.",f"/forget {main.address}","forgotten")
    read("a",main,None,i % 2 == 1)
    read("a",extra,extra.original,i % 2 == 1)
    read("b",main,rival,True)
    for stream in ("ba" if i % 2 else "ab"):
        add(stream,"/scope off","/scope off","disabled")
    return dict(id=f"{family}-{name}", family=family, turns=turns)


def histories():
    """Return new objects on each call. No randomness, model, parser or mutable test state."""
    return [_story(family,i,row) for family,stories in _STORIES.items()
            for i,row in enumerate(stories)]
