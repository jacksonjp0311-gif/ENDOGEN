"""Guard uncertain conversational changes. Explicit slash commands stay literal."""
import re

from . import intent10, scope08

_TENTATIVE = re.compile(r"\b(?:likely|unlikely|I[ -](?:reckon|presume|gather|bet|feel))\b", re.I)


def route(line, enabled):
    command, lead = intent10.route(line, enabled)
    if enabled and not line.startswith("/") and command.startswith(("/teach ", "/replace ")):
        if _TENTATIVE.search(command.split(" ", 3)[3]):
            raise scope08.Clarify("Give a definite value in one complete instruction. Nothing was changed.")
    return command, lead
