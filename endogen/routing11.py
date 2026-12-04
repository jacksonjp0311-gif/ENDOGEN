"""The application and dry run share exactly one opt-in and authorization boundary."""
from . import intent11
from .line import validate


def assess(line, enabled):
    """Return the request, optional suggestion lead and session scope setting."""
    text = validate(line).strip()
    first, _, rest = text.partition(" ")
    if first == "/scope":
        mode = rest.strip()
        if mode not in ("", "on", "off"):
            raise ValueError("Use /scope, /scope on or /scope off.")
        return text, None, enabled if not mode else mode == "on"
    request, lead = intent11.route(text, enabled)
    if (not text.startswith("/") and request.startswith(("/teach ", "/replace ", "/forget ", "/rollback"))
            and (not enabled or first.lower() not in ("remember","update","correct","forget"))):
        raise ValueError("An explicit change instruction is required.")
    return request, lead, enabled
