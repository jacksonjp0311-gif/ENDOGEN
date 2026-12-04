"""Validate the complete request before any splitting or canonicalization."""


def validate(line):
    # Console callers may supply one line ending. All other control characters
    # and non-ASCII whitespace must be rejected before syntax can consume them.
    if line.endswith("\r\n"):
        line = line[:-2]
    elif line.endswith("\n"):
        line = line[:-1]
    if not line.isascii() or not line.isprintable():
        raise ValueError("Use one printable ASCII command")
    return line
