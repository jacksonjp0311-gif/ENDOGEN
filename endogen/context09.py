"""Stateless routing for an explicitly enabled stream. No access to saved values."""
import re

from . import scope08

HELP = """Contextual requests with /scope on
What snack do I like best?  |  Suggest a snack I would like.
I'm packing lunch. What should I pack for a snack?
Where should we meet for project sky?  |  Who should I contact for project sky?
What venue did I choose for project sky?
Correct the venue of project sky to west hall.
I need a color for project sky. What should I use?
Use one complete request. Ask /chat for general advice without memory."""

# Only these explicit task frames authorize a contextual read. No topic-only trigger.
_PERSON = r"(?P<field>snack|drink|meal|dessert|book|movie|song|color|game|fruit|tea)"
_PROJECT = r"project (?P<name>[a-z]+)"
_SUGGEST = (
    rf"(?:suggest|recommend) (?:a|an) {_PERSON} (?:I'd|I would|I might) (?:like|enjoy)[.!]?",
    rf"(?:I'm packing lunch\. |I'm planning a picnic\. )?what should I pack for (?:a|an) {_PERSON}\?",
    rf"(?:I'm choosing a gift\. )?which {_PERSON} (?:would suit me|should I pick for myself)\?",
    rf"what {_PERSON} should I (?:bring for myself|choose for myself|order for myself)\?",
)
_TASK = (
    (rf"(?:I'm drafting (?:the|an) invitation\. )?where should we meet for {_PROJECT}\?", "venue", "Suggested meeting place"),
    (rf"(?:who should I contact|who should we contact) for {_PROJECT}\?", "contact", "Suggested contact"),
    (rf"when should we meet for {_PROJECT}\?", "time", "Suggested meeting time"),
    (rf"what color should I use for {_PROJECT}\?", "color", "Suggested color"),
    (rf"I need a (?P<field>color|venue|title|theme) for {_PROJECT}\. What should I use\?", None, None),
)
_DIRECT = (
    r"what (?P<field>[a-z]+) do I like best\?",
    r"(?:remind me of|tell me) my favorite (?P<field>[a-z]+)[.?]?",
    rf"what (?P<field>[a-z]+) did I (?:choose|pick|set) for {_PROJECT}\?",
    rf"(?:remind me of|tell me) the (?P<field>[a-z]+) (?:for|of) {_PROJECT}[.?]?",
)
_AMBIGUOUS = ("Specify one preference or named project, for example 'Suggest a snack I would like.' "
              "or 'Where should we meet for project sky?'. Use /chat for general advice.")
_UNCERTAIN = re.compile(
    r"\b(?:if|unless|maybe|might|perhaps|possibly|probably|instead|provided|assuming|when|until|"
    r"except|but|only|not|never|then|also|either|neither|nor|please|could|would|should|actually|"
    r"delete|change|replace|correct|revise|save|teach)\b", re.I)


def _read(name, field, lead=None):
    name = name.lower() if name else ""
    field = field.lower()
    if name in scope08._UNCLEAR or name == "favorite" or field in scope08._UNCLEAR:
        raise scope08.Clarify(_AMBIGUOUS)
    return f"/query {name or 'favorite'} {field}", lead


def route(line, enabled):
    """Return an existing command and optional display lead, never an answer."""
    if not enabled or line.startswith("/"):
        return line, None
    text = " ".join(line.split())
    for pattern in _SUGGEST:
        m = re.fullmatch(pattern, text, re.I)
        if m:
            return _read(None, m["field"], "Suggested " + m["field"].lower())
    for pattern, field, lead in _TASK:
        m = re.fullmatch(pattern, text, re.I)
        if m:
            return _read(m["name"], field or m["field"], lead or "Suggested " + m["field"].lower())
    for pattern in _DIRECT:
        m = re.fullmatch(pattern, text, re.I)
        if m:
            return _read(m.groupdict().get("name"), m["field"])
    if re.fullmatch(r"(?:what is|what's|define) (?:a |an )?project(?: [a-z]+)?\?", text, re.I):
        # A general definition with an article, or "what is project?" alone.
        if re.search(r"\b(?:a|an) project\b|\bproject\?$", text, re.I):
            return "/chat " + line, None
    if re.match(r"(?:where|when) should we meet\b|who should (?:we|I) contact\b", text, re.I):
        raise scope08.Clarify(_AMBIGUOUS)
    if re.search(r"\b(?:I'd like|I would like|for myself|suit me|I like best|usual|favorite)\b", text, re.I):
        if not re.search(r"\bmy favorite\b", text, re.I):
            raise scope08.Clarify(_AMBIGUOUS)
    # Full-line replacement grammar still requires an existing addressed binding.
    if re.match(r"correct ", text, re.I):
        text = "Update " + text.split(" ", 1)[1]
    command = scope08.translate(text, True)
    if command.startswith(("/teach ", "/replace ")):
        value = command.split(" ", 3)[3]
        if _UNCERTAIN.search(value):
            raise scope08.Clarify("Give one definite value without conditions. Nothing was changed.")
    if command.startswith("/chat "):
        return "/chat " + line, None
    return command, None


def translate(line, enabled):
    return route(line, enabled)[0]
