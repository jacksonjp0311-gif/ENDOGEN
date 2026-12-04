"""One explicit command at a time. Only numerical state crosses calls."""
from dataclasses import dataclass
import math
import time

import torch

from .bank import CAPACITY
from .address import Core
from .persistence import DiskStore
from .reader import Reader, stop_signal
from .relevance import parse, MARKERS
from .state import Memory, STATE_BYTES

HELP = """Use harmless synthetic facts only. Names are one token, values 1–4 tokens.
/teach KEY RELATION VALUE    add a new fact
/replace KEY RELATION VALUE  revise an existing fact
/query KEY RELATION          recall or abstain
/forget KEY RELATION         delete a fact and discard undo
/reset                       discard context, reopen the saved bank
/rollback                    undo one write, consuming the snapshot
/status                      show slots, bytes and numerical geometry
/complete TEXT               unassisted Qwen continuation (also plain text)
/help   /quit"""


@dataclass(frozen=True)
class Profile:
    seed: int = 201
    width: int = 2048
    arm: str = "B_gate"  # Address convention inherited by the matched raw arm.
    key_dim: int = 62
    value_norm: float = math.sqrt(2048)


class Session:
    def __init__(self, rt, text, root, stream, *, tokens=4, reader=None):
        if not 1 <= tokens <= 16:
            raise ValueError("Prose continuation limit is 1–16 tokens")
        self.rt, self.text, self.tokens = rt, text, tokens
        self.reader = reader if reader is not None else Reader(rt)
        self.profile = Profile()
        self.core = Core(self.profile, "shared")
        profile = f"endogen/1/shared/201/raw/{rt.model_sha256}/{rt.library_sha256}"
        self.disk = DiskStore(root, stream, profile, STATE_BYTES)
        state = self.disk.load()
        if state is None:
            self.disk.save(Memory(rt, self.profile, MARKERS, self.core).dumps(), None)
        else:
            self._decode(state)

    def _decode(self, data):
        return Memory.loads(self.rt, self.profile, MARKERS, data, self.core)

    def open_bank(self):
        payload = self.disk.load()
        if payload is None:
            raise ValueError("State disappeared. Reopen explicitly")
        return self._decode(payload)

    @torch.no_grad()
    def _recall(self, memory, q, observe, trace=None):
        output, steps = [], []
        for p in range(4):
            raw, end, conf, member, reason = memory.read(q, p)
            if trace is not None:
                trace.lookup(member, reason, conf, raw)
            if not member or conf <= 0:
                if p:
                    raise RuntimeError("Lost a previously verified next ordinal")
                return dict(status="abstain", reason=reason, active=False, tokens=[])
            # The actual generated prefix is the only continuation available.
            h = self.rt.residuals([(*q, *output)])
            delta, gain = self.reader.apply(self.rt, h, raw[None], torch.tensor([True]))
            logits = self.rt.head(h + delta)[0]
            token = int(logits.argmax())
            stop = stop_signal(memory, q, p, True, end) > 0
            if trace is not None:
                trace.emitted(p, raw, self.rt, token, stop, conf)
            if observe is not None:
                observe(p, h.clone(), delta.clone(), logits.clone())
            steps.append(dict(raw_end=end, stop=stop, confidence=conf, gain=float(gain[0]),
                              displacement=float(delta.norm())))
            output.append(token)
            if stop:
                break
        return dict(status="answer", active=True, tokens=output, steps=steps,
                    text=self.text.decode(output).removeprefix(" "))

    @torch.no_grad()
    def _complete(self, prompt, observe):
        output = []
        for i in range(self.tokens):
            h = self.rt.residuals([(*prompt, *output)])
            logits = self.rt.head(h)[0]
            token = int(logits.argmax())
            if observe is not None:
                observe(i, h.clone(), torch.zeros_like(h), logits.clone())
            output.append(token)
            if token in self.text.end:
                break
        return dict(status="completion", active=False, tokens=output, text=self.text.decode(output))

    def _run(self, cmd, observe, trace=None):
        action = cmd.action
        if action == "complete":
            return self._complete(cmd.ids, observe)
        if action in ("help", "quit"):
            return dict(status=action, text=HELP if action == "help" else "")
        memory = self.open_bank()
        if action == "query":
            return self._recall(memory, cmd.query, observe, trace)
        if action == "status":
            return dict(status="ok", facts=memory.bank.facts, slots=memory.bank.n, capacity=CAPACITY,
                        quarantined=len(memory._blocked()), state_bytes=STATE_BYTES,
                        disk_bytes=self.disk.footprint(), geometry=memory.bank.geometry())
        if action == "reset":
            # No retained conversation or attention/recurrent cache. Revalidate the disk image.
            return dict(status="context_reset", slots=memory.bank.n, facts=memory.bank.facts)
        previous = memory.dumps()
        if action == "rollback":
            restored = self._decode(self.disk.rollback(previous, validate=self._decode))
            return dict(status="rolled_back", facts=restored.bank.facts, slots=restored.bank.n)
        # Reject accidental overwrites and never upsert a missing replacement.
        _, _, _, present, reason = memory.read(cmd.query, 0)
        if trace is not None:
            trace.address(present, reason)
        if action == "teach" and reason != "missing":
            return dict(status="rejected", reason="exists" if present else reason)
        if action in ("replace", "forget") and not present and reason != "quarantined":
            return dict(status="rejected", reason=reason)
        result = memory.delete(cmd.ids) if action == "forget" else memory.store(cmd.ids)
        candidate = memory.dumps()
        if candidate != previous:
            self.disk.save(candidate, previous, retain_previous=action != "forget")
        if result != "ok":
            return dict(status="rejected", reason=result, quarantine_changed=candidate != previous)
        return dict(status={"teach":"taught","replace":"replaced","forget":"forgotten"}[action],
                    facts=memory.bank.facts, slots=memory.bank.n, disk_bytes=self.disk.footprint())

    def execute(self, line, *, observe=None, trace=None):
        start = time.perf_counter()
        cmd = parse(line, self.text)
        if trace is not None:
            trace.parsed(cmd.action)
        result = self._run(cmd, observe, trace)
        return dict(result, seconds=time.perf_counter()-start)
