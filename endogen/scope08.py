"""Translate opt-in, single-line requests. No transcript, bank access or queued action."""
import re

HELP = """Conversational scope (off at startup)
/scope on | /scope off | /scope    enable, disable or inspect this session
Remember that my favorite drink is green tea.
What is my favorite drink?   |   Which drink do I prefer?
Update my favorite drink to cocoa!
Forget my favorite drink.
Remember that the color of project sky is red red.
What color did I save for project sky?
Update the color of project sky to amber!
Forget the color of project sky.
Only explicit directives write. End a sentence with one optional period.
Ordinary conversation uses Qwen in scope. /chat always bypasses memory.
Use complete names each turn. /reset keeps the scope setting. A restart clears it."""

_FIELD = r"(?P<field>[a-z]+)"
_NAME = r"(?P<name>[a-z]+)"
_PERSONAL = rf"my favorite {_FIELD}"
_PROJECT = rf"the {_FIELD} of project {_NAME}"
_SUBJECTS = (_PERSONAL, _PROJECT)
_READ = (
    rf"what(?: is|'s) {_PERSONAL}\?",
    rf"(?:what|which) {_FIELD} do I prefer\?",
    rf"what(?: is|'s) {_PROJECT}\?",
    rf"what {_FIELD} did I save for project {_NAME}\?",
    rf"what did I save as {_PERSONAL}\?",
    rf"what is project {_NAME}'s {_FIELD}\?",
)
_UNCLEAR = frozenset("it its this that their they them these those one either both or and".split())
_HINT = ("Name one preference or project field. Try 'What is my favorite drink?' "
         "or 'What is the color of project sky?'. Use /chat for a general question.")


class Clarify(ValueError):
    """The next line must contain a complete new request."""


def _address(match):
    name, field = match.groupdict().get("name"), match["field"].lower()
    key = name.lower() if name else "favorite"
    if field in _UNCLEAR or key in _UNCLEAR or (name and key == "favorite"):
        raise Clarify(_HINT)
    return f"{key} {field}"


def _value(value):
    # A single final period marks a sentence. A literal ellipsis is one value suffix.
    if value.endswith(".") and not value.endswith(".."):
        value = value[:-1]
    if (not re.fullmatch(r"[A-Za-z0-9]+(?:[ -][A-Za-z0-9]+)*(?:[!;]|\.\.\.)?", value)
            or re.search(r"\b(?:and|or|remember|forget|update)\b", value, re.I)
            or value.rstrip("!;.").lower() in _UNCLEAR):
        raise Clarify("Supply a single explicit value. Use /teach or /correct for literal values.")
    return value


def translate(line, enabled):
    """Run after complete-line validation. Only an enabled session accepts natural writes."""
    if not enabled or line.startswith("/"):
        return line
    line = line.strip()
    for pattern in _READ:
        match = re.fullmatch(pattern, line, re.I)
        if match:
            return f"/query {_address(match)}"
    for subject in _SUBJECTS:
        for verb, pattern in (
            ("teach", rf"remember that {subject} is (?P<value>.+)"),
            ("replace", rf"update {subject} to (?P<value>.+)"),
            ("forget", rf"forget {subject}\.?"),
        ):
            match = re.fullmatch(pattern, line, re.I)
            if match:
                command = f"/{verb} {_address(match)}"
                if verb == "forget":
                    return command
                return f"{command} {_value(match['value'])}"
    if (re.match(r"(?:remember|update|forget|correct|change|replace|delete)\b", line, re.I)
            or re.search(r"\b(?:my|mine|our|its|their|saved|project|remember|prefer)\b", line, re.I)
            or re.match(r"(?:what|which|where|who)\b.*\b(?:it|that|they|those|this|them)\b", line, re.I)):
        raise Clarify(_HINT)
    return "/chat " + line
