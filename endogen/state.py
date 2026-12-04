"""Static role grammar and checked numerical stream. No history enters the parser."""
from hashlib import sha256
from struct import Struct
import sys

import torch

from .address import Core, row_directions
from .bank import BYTES, Bank, MAX_LENGTH, fingerprint, solve


_HEADER = Struct("<4sIQ")
_MAGIC = b"IW30"
STATE_BYTES = BYTES + _HEADER.size + 32


def _patterns(markers, query):
    """Each slot is filled from the current token stream, never a label book."""
    kind = "query" if query else "store"
    for i, (km, rm, vm) in enumerate(markers["fields"]):
        for parts in (([km], "key", [rm], "relation"), ([rm], "relation", [km], "key")):
            lead = (markers[kind][i], *parts)
            if query:
                yield (*lead, [vm])
            else:
                yield (*lead, [markers["today"], vm], "value")
                yield (*lead, [vm], "value", [markers["today"]])
    yield from markers.get("nl", {}).get(kind, ())


def _reserved(markers):
    reserved = {markers["today"]}
    for field in markers["fields"]:
        reserved.update(field)
    for kind in ("query", "store"):
        for phrase in markers[kind]:
            reserved.update(phrase)
    for patterns in markers.get("nl", {}).values():
        for pattern in patterns:
            for part in pattern:
                if not isinstance(part, str):
                    reserved.update(part)
    return reserved


def _matches(ids, markers, query, strict):
    """Full-match grammar with one variable-width span. Also supports quarantine attribution."""
    reserved = _reserved(markers)
    for pattern in _patterns(markers, query):
        size = len(ids) - sum((0 if part == "value" else 1) if isinstance(part, str)
                              else len(part) for part in pattern)
        if query and size != 0 or not query and (size < 0 or strict and not 1 <= size <= MAX_LENGTH):
            continue
        pos, roles, value = 0, {}, ()
        for part in pattern:
            if part == "value":
                value = tuple(range(pos, pos+size))
                if strict and any(ids[i] in reserved for i in value):
                    break
                pos += size
            elif isinstance(part, str):
                if part not in ("key", "relation") or part in roles or ids[pos] in reserved:
                    break
                roles[part] = pos
                pos += 1
            else:
                if tuple(ids[pos:pos+len(part)]) != tuple(part):
                    break
                pos += len(part)
        else:
            if pos == len(ids) and len(roles) == 2:
                yield roles["key"], roles["relation"], value


def locate(ids, markers, query):
    """Return the unique (key, relation, ordered value positions) or abstain."""
    if not ids or any(type(x) is not int or x < 0 for x in ids):
        return None
    parses = list(_matches(ids, markers, query, strict=True))
    return parses[0] if len(parses) == 1 else None


def _checksum(header, bank):
    h = sha256(header)
    h.update(memoryview(bank.packed.numpy()))
    return h.digest()


def _suppressed(bank, mask):
    """Transient digest set. One bit at the first ordinal suppresses the whole fact."""
    return {tag for i, tag in enumerate(bank.tags.tolist()) if mask & (1 << i)}


class Memory:
    """Single-owner stream. A state tuple is published only after an entire operation."""
    __slots__ = ("rt", "reader", "markers", "core", "_state")
    size = STATE_BYTES

    def __init__(self, rt, reader, markers, core=None):
        if sys.byteorder != "little" or reader.width != 2048:
            raise ValueError("Expected the registered little-endian 2048-wide runtime")
        self.rt, self.reader, self.markers = rt, reader, markers
        self.core = core if core is not None else Core(reader, "shared")
        if self.core.reader is not reader or self.core.family != "shared":
            raise ValueError("Incorrect addressing configuration")
        self.reset()

    @property
    def bank(self):
        return self._state[0]

    def _publish(self, bank, blocked):
        mask = sum(1 << i for i, (tag, p) in enumerate(zip(bank.tags.tolist(), bank.ordinals.tolist()))
                   if p == 0 and tag in blocked)
        header = _HEADER.pack(_MAGIC, self.reader.seed, mask)
        self._state = bank, header, _checksum(header, bank)

    def _valid(self):
        bank, header, digest = self._state
        x = bank.packed
        if (not isinstance(x, torch.Tensor) or x.dtype != torch.uint8 or x.device.type != "cpu"
                or x.shape != (BYTES,) or not x.is_contiguous() or x.storage_offset()
                or x.untyped_storage().nbytes() != BYTES or len(header) != _HEADER.size
                or _checksum(header, bank) != digest):
            return False
        magic, seed, mask = _HEADER.unpack(header)
        if magic != _MAGIC or seed != self.reader.seed or bank._groups() is None:
            return False
        return not mask >> bank.n and all(not (mask & (1 << i)) or p == 0
                                          for i, p in enumerate(bank.ordinals.tolist()))

    def reset(self):
        self._publish(Bank(), set())

    def empty(self):
        return Memory(self.rt, self.reader, self.markers, self.core)

    def clone(self):
        if not self._valid():
            raise ValueError("Corrupt stream")
        other = self.empty()
        other._state = self.bank.clone(), *self._state[1:]
        return other

    def dumps(self):
        if not self._valid():
            raise ValueError("Corrupt stream")
        bank, header, digest = self._state
        return header + bank.packed.numpy().tobytes() + digest

    @classmethod
    def loads(cls, rt, reader, markers, payload, core=None):
        if type(payload) is not bytes or len(payload) != STATE_BYTES:
            raise ValueError("Incorrect stream framing")
        stream = cls(rt, reader, markers, core)
        bank = Bank()
        bank.packed = torch.frombuffer(bytearray(payload[_HEADER.size:-32]), dtype=torch.uint8)
        stream._state = bank, payload[:_HEADER.size], payload[-32:]
        if not stream._valid():
            raise ValueError("Invalid numerical stream or incorrect frozen reader")
        return stream

    def _features(self, ids, loc):
        k, r, _ = loc
        pair = torch.tensor([[ids[k], ids[r]]], dtype=torch.long)
        key, rel = self.rt.base.embed(pair).float()[0]
        return fingerprint(key, rel), key[None], rel[None]

    def _tokens_valid(self, ids):
        return bool(ids) and all(type(x) is int and 0 <= x < len(self.rt.head_weight) for x in ids)

    def _blocked(self):
        return _suppressed(self.bank, _HEADER.unpack(self._state[1])[2])

    def _reject(self, blocked, tag, reason):
        # Never change the ridge payload after a rejected operation. If no
        # unique binding is inferable we cannot know which prior value is stale.
        blocked.update(self.bank.tags.tolist() if tag is None else (tag,))
        self._publish(self.bank, blocked)
        return reason

    @torch.no_grad()
    def _change(self, ids, delete):
        if not self._valid():
            return "corrupt"
        blocked = self._blocked()
        if not self._tokens_valid(ids):
            return self._reject(blocked, None, "invalid")
        loc = locate(ids, self.markers, delete)
        tag = None
        try:
            if loc is None:
                # Relax span length only to identify an affected binding. Never
                # admit an update from this parse.
                pairs = {(k,r) for k,r,_ in _matches(ids, self.markers, delete, strict=False)}
                if len(pairs) == 1:
                    tag = self._features(ids, (*pairs.pop(), ()))[0]
                return self._reject(blocked, tag, "selector")
            tag, key, rel = self._features(ids, loc)
            candidate = self.bank.clone()
            if delete:
                status = candidate.delete(tag, self.core.address(key, rel, 0)[0])
            else:
                values = loc[2]
                u = torch.stack([self.core.address(key, rel, p)[0] for p in range(len(values))])
                v = row_directions(self.rt, [ids[i] for i in values]) * self.reader.value_norm
                end = v.new_full((len(v),1), -1.)
                end[-1] = 1.
                status = candidate.write(tag, u, torch.cat((v,end), dim=1))
        except ValueError:
            return self._reject(blocked, tag, "invalid")
        if status != "ok":
            return self._reject(blocked, tag, status)
        blocked.discard(tag)
        self._publish(candidate, blocked)
        return status

    def store(self, ids):
        return self._change(ids, False)

    def delete(self, ids):
        return self._change(ids, True)

    @staticmethod
    def _no(reason, conf=-3.):
        return torch.zeros(2048, dtype=torch.float32), 0., conf, False, reason

    @torch.no_grad()
    def read(self, ids, p):
        if not self._valid():
            return self._no("corrupt")
        if type(p) is not int or not 0 <= p < MAX_LENGTH or not self._tokens_valid(ids):
            return self._no("invalid")
        loc = locate(ids, self.markers, True)
        if loc is None:
            return self._no("selector")
        try:
            tag, key, rel = self._features(ids, loc)
            q = self.core.address(key, rel, p)[0]
        except ValueError:
            return self._no("invalid")
        blocked = self._blocked()
        if tag in blocked:
            return self._no("quarantined")
        bank = self.bank
        matches = ((bank.tags == tag) & (bank.ordinals == p)).nonzero().flatten()
        if len(matches) == 0:
            return self._no("missing")
        if len(matches) != 1 or not torch.equal(bank.U[int(matches[0])], q):
            return self._no("ambiguous")
        # Suppressed columns cannot influence other answers through ridge coupling.
        u, v = bank.U, bank.V
        if blocked:
            keep = torch.tensor([t not in blocked for t in bank.tags.tolist()], dtype=torch.bool)
            u, v = u[keep], v[keep]
        y, conf = solve(u, v, q)
        if not conf > 0:
            return self._no("confidence", conf)
        return y[:-1].float(), float(y[-1]), conf, True, "ok"
