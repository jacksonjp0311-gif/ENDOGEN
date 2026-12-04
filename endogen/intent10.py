"""Assess opt-in requests before opening a bank. No remembered text or pending intent."""
import re

from . import context09, scope08

HELP = """More opt-in examples
Which dessert do I usually pick?
I am ordering dessert. What would you suggest for me?
Where is the meeting for project cedar?
I am sending invitations for project cedar. Which venue should I list?
Name a single preference or project. Uncertain edits prompt clarification."""

# Narrow phrases resolve one pair of fields. No topic alone authorizes a read.
_FOOD = r"(?P<field>dessert|snack|meal|drink|tea|fruit)"
_PROJECT = r"project (?P<name>[a-z]+)"
_NEW = (
    (r"which (?P<field>[a-z]+) do I usually (?:pick|choose|order)\?", None, None),
    (rf"where is the meeting for {_PROJECT}\?", "venue", None),
    (rf"(?:I am|I'm) ordering (?:a |an )?{_FOOD}\. What would you (?:suggest|recommend) for me\?",
     None, "Suggested {field}"),
    (rf"(?:I am|I'm) sending invitations for {_PROJECT}\. Which venue should I list\?",
     "venue", "Suggested meeting place"),
)
_UNRESOLVED = re.compile(
    r"(?:which (?:venue|contact|time|color) should I list|what would you (?:suggest|recommend) for me|"
    r"where is the meeting|(?:which|what) (?:one|[a-z]+) do I usually (?:pick|choose|order))\??", re.I)
_REFERENCE = frozenset((
    "someone somebody something anyone anybody anything everyone everybody everything nobody "
    "nothing none some any all other another whichever whatever whoever he she him her his hers "
    "i we us ours you your yours me mine my our myself yourself itself themself themselves"
).split()) | scope08._UNCLEAR
_HEDGE = re.compile(
    r"\b(?:apparently|presumably|supposedly|potentially|tentatively|uncertain|unsure|"
    r"depending|whether|suppose|guess|seems?|reportedly|allegedly|"
    r"otherwise|alternatively|pending|doubt|tentative|unclear|"
    r"I[ -](?:think|believe|suppose|imagine|recall|wonder|suspect|hope|assume))\b", re.I)
_NAME_HINT = ("Name one preference or project clearly. Try 'Where is the meeting for project cedar?' "
              "Use /chat for ordinary advice.")


def route(line, enabled):
    """Return an existing command and optional display lead, or request clarification."""
    if not enabled or line.startswith("/"):
        return line, None
    text = " ".join(line.split())
    for pattern, fixed, label in _NEW:
        match = re.fullmatch(pattern, text, re.I)
        if match:
            name = match.groupdict().get("name")
            field = fixed or match["field"].lower()
            if name and name.lower() == "favorite":
                raise scope08.Clarify(_NAME_HINT)
            command = f"/query {name.lower() if name else 'favorite'} {field}"
            lead = label.format(field=field) if label else None
            break
    else:
        if _UNRESOLVED.fullmatch(text):
            raise scope08.Clarify(_NAME_HINT)
        command, lead = context09.route(line, True)

    # Apply the same checks to old and new natural forms. Never reinterpret chat
    # text or deny a literal slash command because a name resembles a pronoun.
    if command.startswith(("/query ", "/teach ", "/replace ", "/forget ")):
        _, key, field, *values = command.split(" ", 3)
        if key.lower() in _REFERENCE or field.lower() in _REFERENCE:
            raise scope08.Clarify(_NAME_HINT)
        if values and (_HEDGE.search(values[0]) or values[0].rstrip("!;.").lower() in _REFERENCE):
            raise scope08.Clarify("Give a definite value in one complete instruction. Nothing was changed.")
    return command, lead
