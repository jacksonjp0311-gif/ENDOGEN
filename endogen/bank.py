"""Active numerical ridge bank for a single stream, with no text or ID history.

Each logical column is one contiguous row in storage. Only packed crosses
calls. Use one owner per bank and serialize STORE, DELETE and READ.
"""
from hashlib import blake2b

import torch


CAPACITY, RANK, OUTPUT, MAX_LENGTH = 61, 62, 2049, 4
RIDGE = .25
AMBIGUOUS = 1. - 1e-6
U_START = CAPACITY * 8
V_START = U_START + CAPACITY * RANK * 4
ORD_START = V_START + CAPACITY * OUTPUT * 4
COUNT = ORD_START + CAPACITY
BYTES = COUNT + 1 + 2  # Zero padding for comparison with whole int32 replay.


def fingerprint(key, relation):
    """64-bit binding witness from both lexical features, never from IDs."""
    h = blake2b(digest_size=8, person=b"IWT-2.6-binding")
    for x in (key, relation):
        if x.ndim != 1 or x.numel() != OUTPUT - 1 or not torch.isfinite(x).all():
            raise ValueError("Expected a finite lexical embedding")
        h.update(x.detach().cpu().float().numpy().astype("<f4", copy=False).tobytes())
    return int.from_bytes(h.digest(), "little", signed=True)


def _tensor(x, shape):
    return (isinstance(x, torch.Tensor) and x.device.type == "cpu" and
            x.layout == torch.strided and x.dtype == torch.float32 and
            x.shape == shape and bool(torch.isfinite(x).all()))


def _tag(tag):
    return type(tag) is int and -(1 << 63) <= tag < 1 << 63


def _unit(u):
    return bool(((u.double().norm(dim=-1) - 1.).abs() <= 1e-4).all())


def _cosines(u):
    x = torch.nn.functional.normalize(u.double(), dim=1)
    return x @ x.T


@torch.no_grad()
def solve(u, v, q):
    """Transient dual Cholesky solve. Caller validates the fp32 views first."""
    q = q.double()
    if not len(u):
        return q.new_zeros(OUTPUT), 1. - float(q @ q) / RIDGE
    x = u.double()
    a = x @ x.T
    a.diagonal().add_(RIDGE)
    b = x @ q
    w = torch.cholesky_solve(b[:, None], torch.linalg.cholesky(a)).flatten()
    coverage = (q @ q - b @ w) / RIDGE
    return w @ v.double(), 1. - float(coverage)


class Bank:
    """One packed CPU payload. Tags authorize access but never choose an output."""
    __slots__ = ("packed",)

    def __init__(self):
        self.packed = torch.zeros(BYTES, dtype=torch.uint8)

    def clone(self):
        other = Bank()
        other.packed = self.packed.clone()
        return other

    @property
    def n(self):
        return int(self.packed[COUNT])

    @property
    def facts(self):
        return int((self.ordinals == 0).sum())

    @property
    def tags(self):
        return self.packed[:U_START].view(torch.int64)[:self.n]

    @property
    def U(self):
        return self.packed[U_START:V_START].view(torch.float32).view(CAPACITY, RANK)[:self.n]

    @property
    def V(self):
        return self.packed[V_START:ORD_START].view(torch.float32).view(CAPACITY, OUTPUT)[:self.n]

    @property
    def ordinals(self):
        return self.packed[ORD_START:COUNT][:self.n]

    def _groups(self):
        """Validate the whole payload and return a disposable insertion-ordered index."""
        x = self.packed
        if (not isinstance(x, torch.Tensor) or x.dtype != torch.uint8 or
                x.device.type != "cpu" or x.shape != (BYTES,) or
                not x.is_contiguous() or x.storage_offset() != 0 or
                x.untyped_storage().nbytes() != BYTES):
            return None
        n = self.n
        if n > CAPACITY or x[COUNT+1:].any():
            return None
        for start, end, stride in ((0, U_START, 8), (U_START, V_START, RANK*4),
                                   (V_START, ORD_START, OUTPUT*4), (ORD_START, COUNT, 1)):
            if x[start+n*stride:end].any():
                return None
        if not n:
            return {}
        u, v = self.U, self.V
        if not (_tensor(u, (n, RANK)) and _unit(u) and _tensor(v, (n, OUTPUT))):
            return None
        if (_cosines(u).fill_diagonal_(0.).abs() >= AMBIGUOUS).any():
            return None
        groups = {}
        last = None
        for i, (tag, p) in enumerate(zip(self.tags.tolist(), self.ordinals.tolist(), strict=True)):
            if tag != last:
                if tag in groups:
                    return None
                start = i
            if p != i - start or p >= MAX_LENGTH:
                return None
            groups[tag] = slice(start, i + 1)
            last = tag
        end = torch.where(torch.roll(self.ordinals, -1) == 0, 1., -1.)
        return groups if torch.equal(end, v[:, -1]) else None

    @torch.no_grad()
    def write(self, tag, u, v, evict=False):
        """Replace one complete binding. FIFO eviction is an explicit alternative only."""
        if (not _tag(tag) or type(evict) is not bool or not isinstance(u, torch.Tensor)
                or u.ndim != 2 or not 1 <= len(u) <= MAX_LENGTH
                or not _tensor(u, (len(u), RANK)) or not _unit(u)
                or not _tensor(v, (len(u), OUTPUT))
                or not bool((v[:-1, -1] == -1).all()) or v[-1, -1] != 1):
            return "invalid"
        groups = self._groups()
        if groups is None:
            return "corrupt"
        old = groups.get(tag, slice(0, 0))
        length = old.stop - old.start
        common = min(len(u), length)
        if not torch.equal(self.U[old][:common], u[:common]):
            return "ambiguous"
        # Reject collisions even with a binding a FIFO transaction would evict.
        cos = _cosines(torch.cat((self.U, u)))[self.n:].abs()
        for i in range(len(u)):
            cos[i, self.n+i] = 0.
            if i < common:
                cos[i, old.start+i] = 0.
        if (cos >= AMBIGUOUS).any():
            return "ambiguous"
        size = self.n - length + len(u)
        if size > CAPACITY and not evict:
            return "full"
        for other in list(groups):
            if size <= CAPACITY:
                break
            if other != tag:
                drop = groups.pop(other)
                size -= drop.stop - drop.start
        # A revision retains its FIFO position. A new binding goes at the tail.
        groups[tag] = None
        return self._commit(groups, tag, u, v)

    @torch.no_grad()
    def delete(self, tag, u0):
        """Require the same independent witnesses as an ordinal-zero query."""
        if not _tag(tag) or not _tensor(u0, (RANK,)) or not _unit(u0):
            return "invalid"
        groups = self._groups()
        if groups is None:
            return "corrupt"
        if tag not in groups:
            if self.n and (_cosines(torch.cat((self.U, u0[None])))[-1, :-1].abs() >= AMBIGUOUS).any():
                return "ambiguous"
            return "missing"
        if not torch.equal(self.U[groups.pop(tag).start], u0):
            return "ambiguous"
        return self._commit(groups)

    def _commit(self, groups, tag=None, u=None, v=None):
        """Build a fresh compact payload. Publish only after full validation."""
        candidate = Bank()
        candidate.packed[COUNT] = CAPACITY
        tags, addresses, values, positions = candidate.tags, candidate.U, candidate.V, candidate.ordinals
        a, b = self.U, self.V
        start = 0
        for key, span in groups.items():
            x, y = (u, v) if key == tag else (a[span], b[span])
            dest = slice(start, start + len(x))
            tags[dest] = key
            addresses[dest] = x
            values[dest] = y
            positions[dest] = torch.arange(len(x), dtype=torch.uint8)
            start = dest.stop
        candidate.packed[COUNT] = start
        if candidate._groups() is None:
            return "corrupt"
        self.packed = candidate.packed
        return "ok"

    @torch.no_grad()
    def read(self, tag, q, p):
        """Return ridge values, end score, coverage confidence and separate membership.

        The caller must require both membership and positive confidence before
        injection or stopping. No value is retrieved by tag or ordinal indexing.
        """
        if (not _tag(tag) or type(p) is not int or not 0 <= p < MAX_LENGTH or
                not _tensor(q, (RANK,)) or not _unit(q)):
            return torch.zeros(OUTPUT-1), 0., -3., False
        groups = self._groups()
        if groups is None:
            return torch.zeros(OUTPUT-1), 0., -3., False
        span = groups.get(tag)
        member = (span is not None and span.start+p < span.stop and
                  torch.equal(self.U[span.start+p], q))
        y, confidence = solve(self.U, self.V, q)
        return y[:-1].float(), float(y[-1]), confidence, member

    @torch.no_grad()
    def geometry(self):
        """Offline geometry of the current active set, one observation per bank."""
        if self._groups() is None:
            raise ValueError("Invalid bank")
        result = dict(n=self.n, facts=self.facts, bytes=self.packed.numel(), condition=1.,
                      rank=0, effective_rank=0., max_abs_cosine=0., collisions=0,
                      exact_collisions=0)
        if self.n:
            x = self.U.double()
            gram = _cosines(x)
            vals = torch.linalg.eigvalsh(x @ x.T) + RIDGE
            singular = torch.linalg.svdvals(torch.nn.functional.normalize(x, dim=1))
            pairs = gram[torch.tril_indices(self.n, self.n, -1).unbind()].clamp(-1., 1.)
            result.update(condition=float(vals[-1]/vals[0]),
                          rank=int((singular > singular[0]*RANK*torch.finfo(torch.float32).eps).sum()),
                          effective_rank=float(gram.trace().square()/gram.square().sum()),
                          max_abs_cosine=float(pairs.abs().max()) if len(pairs) else 0.,
                          collisions=int((pairs.abs() >= .9).sum()),
                          exact_collisions=int((pairs >= AMBIGUOUS).sum()))
        return result
