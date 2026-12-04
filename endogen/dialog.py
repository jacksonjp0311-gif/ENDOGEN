"""Translate only explicitly marked commands, after line validation."""
import re

USAGE = "/ask What RELATION is KEY?\n/ask What is KEY's RELATION?"
_DIRECT = re.compile(r"What ([A-Za-z]+) is ([A-Za-z]+)\?")
_POSSESSIVE = re.compile(r"What is ([A-Za-z]+)'s ([A-Za-z]+)\?")


class AmbiguousQuestion(ValueError):
    """A marked request offers more than one question or alternative."""


def translate(line):
    """Keep plain text intact. The v0.4 parser handles the original forms."""
    command, _, rest = line.strip().partition(" ")
    if command == "/correct":
        return "/replace " + rest
    if command == "/reload":
        if rest:
            raise ValueError("Use /reload without arguments.")
        return "/reset"
    if command != "/ask":
        return line
    if rest.count("?") > 1:
        raise AmbiguousQuestion("Ask about one key and one relation at a time.")
    direct = _DIRECT.fullmatch(rest)
    if direct:
        relation, key = direct.groups()
        return f"/query {key} {relation}"
    possessive = _POSSESSIVE.fullmatch(rest)
    if possessive:
        key, relation = possessive.groups()
        return f"/query {key} {relation}"
    return line
