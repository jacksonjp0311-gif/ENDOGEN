"""Local numerical state. A private, trusted directory belongs to one user.

The envelope contains the current bank and, optionally, its direct predecessor.
The checksum detects corruption and misfiled streams. It is not authentication.
"""

from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import re
import struct
from typing import Iterator


_MAGIC = b"ENDGN001"
_HEADER = struct.Struct("<8sQB32s")  # schema, payload bytes, copies, stream/profile hash
_DIGEST = sha256().digest_size
OVERHEAD = _HEADER.size + _DIGEST


class ConflictError(RuntimeError):
    """A read-modify-write transaction used stale state."""


class NoRollbackError(RuntimeError):
    """There is no earlier generation in this stream."""


class DiskStore:
    """Atomic, content-checked replacement of a fixed-size state.

    All cooperating readers and writers lock the same empty sidecar, which
    stays in place across os.replace. The lock is released on process exit.
    Explicit rollback consumes the undo snapshot. Passing retain_previous=False
    discards both previous copies, useful for deletion. This is logical deletion
    and cannot erase external backups, filesystem history or copied bytes.
    """

    def __init__(self, root: Path, stream: str, profile: str, size: int):
        if not isinstance(stream, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", stream):
            raise ValueError("Use a 1–64 character ASCII stream ID starting with a letter or digit")
        if not isinstance(profile, str) or not profile.strip():
            raise ValueError("A nonempty model profile is required")
        if type(size) is not int or not 0 < size < 2**63:
            raise ValueError("Invalid fixed payload size")
        self.size = size
        self._binding = sha256(stream.encode("ascii") + b"\0" + profile.encode("utf8")).digest()
        root = Path(root).resolve()
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        stem = sha256(stream.encode("ascii")).hexdigest()
        self.path = root / (stem + ".bank")
        self._lock = root / (stem + ".lock")
        self._pending = root / (stem + ".pending")

    @contextmanager
    def _locked(self) -> Iterator[None]:
        with self._lock.open("a+b", buffering=0) as lock:
            if os.name == "nt":
                import msvcrt

                lock.seek(0)
                # Range locking can extend beyond EOF. The lock file stays empty.
                msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl

                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            # Discard an interrupted write before examining the last commit.
            self._pending.unlink(missing_ok=True)
            yield

    def _validate(self, data: bytes) -> None:
        if not isinstance(data, bytes) or len(data) != self.size:
            raise ValueError("Wrong numerical payload type or size")

    def _read(self) -> tuple[bytes | None, bytes | None]:
        try:
            with self.path.open("rb") as f:
                record = f.read(OVERHEAD + 2 * self.size + 1)
        except FileNotFoundError:
            return None, None
        if len(record) < OVERHEAD:
            raise ValueError("Truncated state")
        magic, size, copies, binding = _HEADER.unpack_from(record)
        if (magic != _MAGIC or binding != self._binding or size != self.size
                or copies not in (1, 2) or len(record) != OVERHEAD + copies * self.size):
            raise ValueError("Invalid schema, length, stream or model profile")
        if sha256(record[:-_DIGEST]).digest() != record[-_DIGEST:]:
            raise ValueError("Corrupt state checksum")
        start = _HEADER.size
        current = record[start:start + self.size]
        previous = record[start + self.size:-_DIGEST] if copies == 2 else None
        return current, previous

    def _commit(self, current: bytes, previous: bytes | None) -> None:
        header = _HEADER.pack(_MAGIC, self.size, 1 if previous is None else 2, self._binding)
        body = header + current + (previous or b"")
        try:
            with self._pending.open("xb") as f:
                f.write(body)
                f.write(sha256(body).digest())
                f.flush()
                os.fsync(f.fileno())
            os.replace(self._pending, self.path)
        finally:
            self._pending.unlink(missing_ok=True)

    def load(self) -> bytes | None:
        """Return only the current payload. Missing streams have no payload."""
        with self._locked():
            return self._read()[0]

    def save(self, data: bytes, expected: bytes | None, *, retain_previous: bool = True) -> None:
        """Commit only when the current bytes still match the caller's input."""
        self._validate(data)
        if expected is not None:
            self._validate(expected)
        if type(retain_previous) is not bool:
            raise ValueError("Expected a boolean rollback policy")
        with self._locked():
            current, _ = self._read()
            if current != expected:
                raise ConflictError("State changed. Reload this stream before saving.")
            self._commit(data, current if retain_previous else None)

    def rollback(self, expected: bytes, *, validate=None) -> bytes:
        """Restore the single prior payload, consuming the undo slot."""
        self._validate(expected)
        with self._locked():
            current, previous = self._read()
            if expected != current:
                raise ConflictError("State changed. Reload this stream before rollback.")
            if previous is None:
                raise NoRollbackError("No rollback snapshot")
            # The outer checksum does not validate the inner state schema.
            if validate is not None:
                validate(previous)
            self._commit(previous, None)
            return previous

    def footprint(self) -> int:
        """Logical file bytes, including undo, metadata and the empty lock."""
        with self._locked():
            try:
                size = self.path.stat().st_size
            except FileNotFoundError:
                size = 0
            return size + self._lock.stat().st_size
