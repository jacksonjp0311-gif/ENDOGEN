"""A narrow explicit command boundary. Prose never opens a bank read."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
from .state import locate
from .line import validate

MARKERS = json.loads(Path(__file__).with_name("markers.json").read_bytes())


@dataclass(frozen=True)
class Command:
    action: str
    ids: tuple = ()
    query: tuple = ()


def parse(line, text):
    line = validate(line).strip()
    if not line:
        raise ValueError("Empty input")
    if not line.startswith("/"):
        return Command("complete", tuple(text.encode(line)))
    name, _, rest = line[1:].partition(" ")
    rest = rest.strip()
    if name == "complete":
        return Command(name, tuple(text.encode(rest)))
    if name in {"rollback", "reset", "status", "help", "quit"} and not rest:
        return Command(name)
    if name not in {"teach", "replace", "query", "forget"}:
        raise ValueError("Unknown command or extra argument. Try /help")
    parts = rest.split(maxsplit=2)
    writing = name in {"teach", "replace"}
    if len(parts) != (3 if writing else 2):
        raise ValueError("Expected KEY RELATION and a value only for teach or replace")

    def field(value):
        if not re.fullmatch("[a-zA-Z]+", value):
            raise ValueError("Use single alphabetic names")
        ids = text.encode(" " + value)
        if len(ids) != 1:
            raise ValueError("Each key and relation must be a single token with leading space")
        return ids[0]

    k, r = map(field, parts[:2])
    km, rm, vm = MARKERS["fields"][0]
    q = (km, k, rm, r, vm)
    if locate(q, MARKERS, True) != (1, 3, ()):
        raise ValueError("Reserved or ambiguous field")
    if not writing:
        return Command(name, q, q)
    value = text.encode(" " + parts[2])
    ids = (*q[:-1], MARKERS["today"], vm, *value)
    if locate(ids, MARKERS, False) != (1, 3, tuple(range(6, len(ids)))):
        raise ValueError("Use one to four unreserved value tokens. No truncation")
    return Command(name, ids, q)
