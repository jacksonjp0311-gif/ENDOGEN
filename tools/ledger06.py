"""Pure accounting checks. These functions cannot run or authorize a campaign."""


def _unique(ids):
    if not isinstance(ids, (list, tuple)):
        raise ValueError("Use a list or tuple of case IDs")
    try:
        seq = tuple(ids)
        if len(seq) != len(set(seq)):
            raise ValueError("Repeated case ID")
        return seq
    except TypeError as error:
        raise ValueError("Use hashable case IDs") from error


def reject_replay(recorded, proposed):
    """Reject any overlap, even if a recorded case scored incorrectly."""
    seen = set(_unique(recorded))
    if seen.intersection(_unique(proposed)):
        raise ValueError("Case already scored")


def require_complete(expected, observed, closed):
    """Gate a finalized run against its exact ordered preregistered case IDs."""
    planned = _unique(expected)
    actual = _unique(observed)
    if not planned or closed is not True or actual != planned:
        raise ValueError("Incomplete, unclosed or out-of-order panel")
