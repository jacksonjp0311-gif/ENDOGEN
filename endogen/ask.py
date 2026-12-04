"""Two explicit question forms for the console, with no model or state access."""
import re

USAGE = "/ask What is the RELATION of KEY?\n/ask Which RELATION does KEY have?"
_QUESTIONS = (
    re.compile(r"What is the ([A-Za-z]+) of ([A-Za-z]+)\?"),
    re.compile(r"Which ([A-Za-z]+) does ([A-Za-z]+) have\?"),
)


def canonicalize(line):
    """Translate a complete /ask form. The usual /query field checks still apply."""
    command, _, question = line.strip().partition(" ")
    if command != "/ask":
        return line
    for pattern in _QUESTIONS:
        match = pattern.fullmatch(question)
        if match:
            relation, key = match.groups()
            return f"/query {key} {relation}"
    raise ValueError("Use exactly one question in either form\n" + USAGE)
