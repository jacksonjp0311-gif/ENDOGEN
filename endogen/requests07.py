"""Stateless syntax for explicitly marked requests. Call only after line validation."""
import re

USAGE = "/ask Can you tell me the RELATION of KEY?\n/ask What's the RELATION of KEY?"
_QUESTION = re.compile(r"(?:Can you tell me|What's) the ([A-Za-z]+) of ([A-Za-z]+)\?")
_REVISION = re.compile(r"([A-Za-z]+) +([A-Za-z]+) += +(.+)")
_FIELDS = {
    "/query": "KEY RELATION",
    "/forget": "KEY RELATION",
    "/correct": "KEY RELATION VALUE",
    "/replace": "KEY RELATION VALUE",
    "/teach": "KEY RELATION VALUE",
}


class IncompleteRequest(ValueError):
    """The caller must explicitly supply all fields again. No pending action."""


def normalize(line):
    command, _, rest = line.strip().partition(" ")
    if command == "/ask":
        # After validation only regular spaces remain. Never normalize value or prose text.
        question = " ".join(rest.split())
        if re.fullmatch(r"[^?]*\?{2,}", question):
            raise ValueError("End the question with a single question mark.")
        match = _QUESTION.fullmatch(question)
        if match:
            relation, key = match.groups()
            return f"/query {key} {relation}"
        return "/ask " + question
    if command == "/revise":
        match = _REVISION.fullmatch(rest.strip())
        if not match:
            raise IncompleteRequest("Supply all three fields as /revise KEY RELATION = VALUE.")
        key, relation, value = match.groups()
        return f"/replace {key} {relation} {value}"
    if command in _FIELDS:
        fields = _FIELDS[command].split()
        count = len(rest.split(maxsplit=2))
        if count < len(fields):
            raise IncompleteRequest(
                f"Supply the {fields[count].lower()}. Use {command} {_FIELDS[command]}."
            )
    return line


def ambiguous(question):
    # Check only after every valid template. Names such as "and" can be valid fields.
    return bool(re.search(r"\b(?:or|and)\b|[a-z] *[,/] *[a-z]", question, re.IGNORECASE))
