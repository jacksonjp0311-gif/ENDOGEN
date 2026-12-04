"""Synthetic byte fixtures only. No model assets are required."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from endogen.persistence import ConflictError, DiskStore, NoRollbackError, OVERHEAD


A, B, C = (bytes([i]) * 32 for i in (1, 2, 3))


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.store = self.open()

    def open(self, stream="blue", profile="fixture-v1", size=32):
        return DiskStore(self.root, stream, profile, size)

    def test_restart_and_exact_size(self):
        self.assertEqual(OVERHEAD, 81)
        self.assertIsNone(self.store.load())
        self.assertEqual(self.store.footprint(), 0)
        self.store.save(A, None)
        self.assertEqual(self.open().load(), A)
        self.assertEqual(self.store.footprint(), 81 + len(A))
        self.open().save(B, A)
        self.open().save(C, B)
        self.assertEqual(self.store.load(), C)
        self.assertEqual(self.store.footprint(), 81 + len(B) + len(C))
        self.assertEqual(sum(p.stat().st_size for p in self.root.iterdir()), self.store.footprint())
        self.assertEqual(self.open().rollback(C), B)
        self.assertEqual(self.store.load(), B)
        self.assertEqual(self.store.footprint(), 81 + len(B))
        with self.assertRaises(NoRollbackError):
            self.open().rollback(B)

    def test_stream_binding_and_profile(self):
        other = self.open("Blue")
        self.store.save(A, None)
        self.assertIsNone(other.load())
        other.save(C, None)
        self.assertEqual(self.store.load(), A)
        self.assertEqual(other.load(), C)
        for bad in (self.open(profile="fixture-v2"), self.open(size=31)):
            with self.assertRaises(ValueError):
                bad.load()
        other.path.write_bytes(self.store.path.read_bytes())
        with self.assertRaises(ValueError):
            other.load()
        with self.assertRaises(ValueError):
            other.save(B, None)

    def test_reject_bad_inputs(self):
        for stream in ("", ".", "..", "../blue", "a/b", "blue ", "X" * 65, "a\0b"):
            with self.assertRaises(ValueError):
                self.open(stream=stream)
        for size in (0, -1, True, "32"):
            with self.assertRaises(ValueError):
                self.open(size=size)
        with self.assertRaises(ValueError):
            self.open(profile="")
        for data in (A[:-1], bytearray(A), None, A + B):
            with self.assertRaises(ValueError):
                self.store.save(data, None)
        self.assertIsNone(self.store.load())

    def test_schema_checksum_and_trailing_data_fail_closed(self):
        self.store.save(A, None)
        self.store.save(B, A)
        original = self.store.path.read_bytes()
        header_change = b"BADMAGIC" + original[8:-32]
        cases = [original[:12], original[:-1], original + b"x",
                 header_change + sha256(header_change).digest()]
        for offset in (-1, -33, -65):
            changed = bytearray(original)
            changed[offset] ^= 1
            cases.append(bytes(changed))
        for case in cases:
            with self.subTest(size=len(case)):
                self.store.path.write_bytes(case)
                with self.assertRaises(ValueError):
                    self.store.load()
                with self.assertRaises(ValueError):
                    self.store.save(C, B)
                with self.assertRaises(ValueError):
                    self.store.rollback(B)
                self.assertEqual(self.store.path.read_bytes(), case)

    def test_forget_discards_undo(self):
        self.store.save(A, None)
        self.store.save(B, A)
        self.store.save(C, B, retain_previous=False)
        self.assertEqual(self.open().load(), C)
        self.assertEqual(self.store.footprint(), 81 + len(C))
        for value in (A, B):
            self.assertNotIn(value, self.store.path.read_bytes())
        with self.assertRaises(NoRollbackError):
            self.store.rollback(C)

    def test_stale_write_and_stale_undo(self):
        self.store.save(A, None)
        other = self.open()
        other.save(B, A)
        with self.assertRaises(ConflictError):
            self.store.save(C, A)
        with self.assertRaises(ConflictError):
            self.store.save(C, None)
        with self.assertRaises(ConflictError):
            self.store.rollback(A)
        self.assertEqual(self.store.load(), B)
        self.assertEqual(other.rollback(B), A)

    def test_failed_replace_leaves_committed_bytes_intact(self):
        self.store.save(A, None)
        self.store.save(B, A)
        before = self.store.path.read_bytes()
        with patch("endogen.persistence.os.replace", side_effect=OSError("fixture")):
            with self.assertRaises(OSError):
                self.store.save(C, B)
            with self.assertRaises(OSError):
                self.store.rollback(B)
        self.assertEqual(self.store.path.read_bytes(), before)
        self.assertFalse(list(self.root.glob("*.pending")))
        self.store.path.with_suffix(".pending").write_bytes(b"interrupted")
        self.assertEqual(self.open().load(), B)
        self.assertFalse(list(self.root.glob("*.pending")))
        self.assertEqual(self.store.rollback(B), A)

    def test_two_writers_only_one_commit(self):
        self.store.save(A, None)
        ready = Barrier(2, timeout=10)

        def write(value):
            stream = self.open()
            initial = stream.load()
            ready.wait()
            try:
                stream.save(value, initial)
                return value
            except ConflictError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            accepted = list(pool.map(write, (B, C)))
        self.assertEqual(accepted.count(None), 1)
        self.assertIn(self.store.load(), accepted)
        self.assertEqual(self.store.rollback(self.store.load()), A)
