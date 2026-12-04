"""Exercise both fault containment and unmodified valid reads without Qwen."""
import tempfile
import unittest
from unittest.mock import patch

import torch

from endogen.console import dispatch
from endogen.engine import Session as Reference
from endogen.lifecycle10 import Session
from endogen.reader import RawReader
from test_flow import Fake, Words


class Protection(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.rt = Fake()
        reader = RawReader.__new__(RawReader)
        reader.factor = torch.eye(2048)
        args = (self.rt, Words(), temp.name, "fault")
        self.app = Session(*args,reader=reader,tokens=1)
        self.ref = Reference(*args,reader=reader,tokens=1)
        self.assertEqual(dispatch(self.app,"/teach bird color red blue")["status"],"taught")
        self.image = self.app.disk.path.read_bytes()

    def test_reference_free_running_and_nonuse(self):
        a = dispatch(self.app,"/query bird color")
        b = dispatch(self.ref,"/query bird color")
        for k in ("tokens","text","steps","ordinals"):
            self.assertEqual(a[k], b[k])
        self.assertEqual(a["lifecycle"]["reason"], "saved_direct")
        self.assertEqual(a["lifecycle"]["validation"],"verified")
        with patch.object(self.app,"open_bank",side_effect=AssertionError):
            self.assertEqual(dispatch(self.app,"/complete tree")["lifecycle"]["reason"],"ordinary_completion")
        self.assertEqual(self.image,self.app.disk.path.read_bytes())

    def test_no_silent_partial_on_failed_lookahead(self):
        bank = self.app.open_bank()
        read = bank.read
        def fail(q, pos):
            return read(q,pos) if pos == 0 else bank._no("confidence")
        with patch.object(type(bank),"read",side_effect=fail):
            old = dispatch(self.ref,"/query bird color")
            self.assertEqual(old["text"],"red")
            self.rt.seen.clear()
            result = dispatch(self.app,"/query bird color")
            self.assertEqual(result["status"],"abstain")
            self.assertEqual(result["lifecycle"]["validation"],"blocked")
            self.assertEqual(self.rt.seen,[])
        self.assertEqual(self.image,self.app.disk.path.read_bytes())

    def test_nan_direction_never_reaches_generation(self):
        bank = self.app.open_bank()
        with patch.object(type(bank),"read",return_value=(torch.full((2048,),float("nan")),1.,1.,True,"ok")):
            result = dispatch(self.app,"/query bird color")
            self.assertEqual(result["reason"],"invalid_retrieval")
            self.assertFalse(self.rt.seen)

    def test_late_output_failure_withholds_prefix_and_json(self):
        frames = []
        original = self.app.reader.apply
        count = 0
        def bad(*args):
            nonlocal count
            count += 1
            d,g = original(*args)
            if count == 2:
                d.fill_(float("nan"))
            return d,g
        with patch.object(self.app.reader,"apply",side_effect=bad):
            r = dispatch(self.app,"/query bird color",lambda *args:frames.append(args))
        self.assertEqual(r["status"],"error")
        self.assertFalse(set(("text","tokens","ordinals")) & r.keys())
        self.assertFalse(frames)
        self.assertEqual(self.image,self.app.disk.path.read_bytes())

    def test_rejection_and_one_step_recovery(self):
        r = dispatch(self.app,"/teach bird color blue")
        self.assertEqual(r["lifecycle"]["reason"],"exists")
        self.assertEqual(self.image,self.app.disk.path.read_bytes())
        dispatch(self.app,"/replace bird color gold")
        dispatch(self.app,"/rollback")
        self.assertEqual(dispatch(self.app,"/query bird color")["text"], "red blue")
        dispatch(self.app,"/forget bird color")
        self.assertEqual(dispatch(self.app,"/rollback")["status"],"error")
        self.assertEqual(dispatch(self.app,"/query bird color")["status"],"abstain")
