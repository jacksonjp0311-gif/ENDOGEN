"""Checked sessions with real numerical state, a synthetic head and no model files."""
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.cli import dispatch
from endogen.lifecycle10 import Session
from endogen.persistence import ConflictError
from endogen.reader import RawReader
from endogen.state import STATE_BYTES
from test_flow import Fake, Words


class StateIntegrity(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.rt = Fake()
        reader = RawReader.__new__(RawReader)
        reader.factor = torch.eye(2048)
        self.reopen = lambda name="alpha": Session(
            self.rt, Words(), temp.name, name, reader=reader, tokens=1
        )
        self.app = self.reopen()
        self.disk = self.app.disk
        self.run_line("/teach bird color red blue", "taught")
        self.initial = self.disk.load()
        self.run_line("/replace bird color gold", "replaced")
        self.image = self.disk.path.read_bytes()

    def run_line(self, line, status, app=None):
        result = dispatch(app or self.app, line)
        self.assertEqual(result["status"], status, result)
        return result

    def test_precommit_faults_preserve_current_and_undo(self):
        for boundary in ("fsync", "replace"):
            for line in ("/replace bird color blue", "/forget bird color", "/rollback"):
                with self.subTest(boundary=boundary, line=line):
                    with patch("endogen.persistence.os." + boundary, side_effect=OSError("test fault")):
                        self.run_line(line, "error")
                    self.assertEqual(self.disk.path.read_bytes(), self.image)
                    self.assertFalse(self.disk.path.with_suffix(".pending").exists())
        restored = self.reopen()
        self.assertEqual(self.run_line("/query bird color", "answer", restored)["text"], "gold")
        self.run_line("/rollback", "rolled_back", restored)
        self.assertEqual(self.disk.load(), self.initial)
        self.run_line("/rollback", "error")
        self.assertEqual(self.run_line("/query bird color", "answer")["text"], "red blue")

    def test_orphan_stage_never_wins(self):
        pending = self.disk.path.with_suffix(".pending")
        self.run_line("/replace bird color green", "replaced")
        committed = self.disk.path.read_bytes()
        for orphan in (self.image[:71], self.image):
            pending.write_bytes(orphan)
            fresh = self.reopen()
            self.assertFalse(pending.exists())
            self.assertEqual(self.disk.path.read_bytes(), committed)
            self.assertEqual(self.run_line("/query bird color", "answer", fresh)["text"], "green")

    def test_conflicts_and_rejections_do_not_consume_undo(self):
        with self.assertRaises(ConflictError):
            self.disk.save(self.initial, self.initial)
        with self.assertRaises(ConflictError):
            self.disk.rollback(self.initial)
        self.run_line("/teach bird color blue", "rejected")
        self.run_line("/forget lake color", "rejected")
        self.assertEqual(self.disk.path.read_bytes(), self.image)
        self.run_line("/rollback", "rolled_back")
        self.assertEqual(self.disk.load(), self.initial)

    def test_deletion_discards_predecessor_and_survives_later_undo(self):
        self.assertEqual(STATE_BYTES, 515684)
        self.assertEqual(self.disk.footprint(), 1031449)
        self.run_line("/teach lake color blue", "taught")
        self.run_line("/forget bird color", "forgotten")
        self.assertEqual(self.disk.footprint(), 515765)
        self.run_line("/rollback", "error")
        self.run_line("/replace lake color green", "replaced")
        self.run_line("/rollback", "rolled_back")
        fresh = self.reopen()
        self.run_line("/query bird color", "abstain", fresh)
        self.assertEqual(self.run_line("/query lake color", "answer", fresh)["text"], "blue")

    def test_misfiled_or_damaged_stream_fails_closed(self):
        other = self.reopen("beta")
        self.run_line("/teach bird color green", "taught", other)
        foreign = other.disk.path.read_bytes()

        def flip(index):
            changed = bytearray(self.image)
            changed[index] ^= 1
            return bytes(changed)

        # Change a byte in each copy and in the digest independently.
        for case, damaged in (("stream", foreign), ("truncated", self.image[:-1]),
                              ("current", flip(80)), ("undo", flip(STATE_BYTES + 80)),
                              ("digest", flip(-1))):
            with self.subTest(case=case):
                self.disk.path.write_bytes(damaged)
                with self.assertRaises(ValueError):
                    self.reopen()
                for line in ("/query bird color", "/replace bird color blue", "/rollback"):
                    result = self.run_line(line, "error")
                    self.assertFalse({"text", "tokens"} & result.keys())
                self.assertEqual(self.disk.path.read_bytes(), damaged)
        self.assertEqual(other.disk.path.read_bytes(), foreign)
        self.assertEqual(self.run_line("/query bird color", "answer", other)["text"], "green")

    def test_wrong_profile_cannot_open_or_rewrite(self):
        for field in ("library_sha256", "model_sha256"):
            with self.subTest(field=field), patch.object(self.rt, field, "unmatched"):
                with self.assertRaises(ValueError):
                    self.reopen()
                self.assertEqual(self.disk.path.read_bytes(), self.image)

    def test_rollback_validates_inner_snapshot_before_commit(self):
        # A lower-level writer can frame a fixed-size but invalid inner payload.
        # Outer checksums are valid here, unlike accidental single-bit damage.
        good = self.disk.load()
        bad = bytes(STATE_BYTES)
        self.disk.save(bad, good)
        self.disk.save(good, bad)
        image = self.disk.path.read_bytes()
        self.run_line("/rollback", "error")
        self.assertTrue(self.disk.path.read_bytes() == image, "failed rollback changed the envelope")
        self.assertEqual(self.run_line("/query bird color", "answer", self.reopen())["text"], "gold")

    def test_ordinary_completion_is_independent_of_saved_state(self):
        with patch.object(self.disk, "load", side_effect=AssertionError("unexpected state read")):
            result = self.run_line("/complete bird color", "completion")
        self.assertFalse(result["active"])
        self.assertEqual(self.rt.seen, [(1, 2)])
        self.assertEqual(self.disk.path.read_bytes(), self.image)
