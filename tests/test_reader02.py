"""Direction-specific gain, framing and v0.1 replay compatibility."""
import tempfile
import unittest
from pathlib import Path

import torch

from endogen.engine import Session
from endogen.reader import Reader, RawReader
from endogen.state import STATE_BYTES
from endogen.relevance import parse
from tools.punctuation_case import fixture


class GainTest(unittest.TestCase):
    def test_same_head_only_gain_changes(self):
        rt,h,r=fixture()
        before,after=RawReader(rt),Reader(rt)
        on=torch.tensor([True])
        d0,t0=before.apply(rt,h,r,on)
        d1,t1=after.apply(rt,h,r,on)
        self.assertTrue(torch.equal(before.factor,after.factor))
        self.assertEqual(int(rt.head(h+d0).argmax()),1)
        self.assertEqual(int(rt.head(h+d1).argmax()),0)
        torch.testing.assert_close(d0/t0,d1/t1)
        self.assertLess(float(t0),float(t1))
        self.assertLessEqual(float(t1),.300001)

    def test_old_gain_when_clear_and_at_tie(self):
        a=torch.tensor([[20.,-10.],[0.,0.],[0.,0.]])
        b=torch.zeros_like(a)
        w=torch.tensor([[1.,0.]]).expand_as(a)
        raw=torch.tensor([.26,.26,.04])
        white=torch.tensor([.14,.14,.25])
        result=Reader.choose(a,b,w,raw,white)
        self.assertTrue(torch.equal(result,torch.tensor([.14,.26,.04])))
        self.assertTrue(torch.equal(RawReader.choose(a,b,w,raw,white),raw.minimum(white)))

    def test_vocab_relabeling_and_no_activation(self):
        rt,h,r=fixture()
        active=torch.tensor([True])
        old=Reader(rt)
        d0,t0=old.apply(rt,h,r,active)
        off,gain=old.apply(rt,h,r,~active)
        self.assertEqual((off.count_nonzero(),gain.count_nonzero()),(0,0))
        with torch.no_grad():
            rt.head_weight.copy_(rt.head_weight[[2,0,3,1]])
        new=Reader(rt)
        d1,t1=new.apply(rt,h,r,active)
        torch.testing.assert_close(d0,d1)
        torch.testing.assert_close(t0,t1)
        self.assertEqual(int(rt.head(h+d1).argmax()),1)

    def test_no_change_to_serialized_state(self):
        from test_flow import Fake, Words
        with tempfile.TemporaryDirectory() as tmp:
            rt=Fake()
            def open_stream(cls):
                net=cls.__new__(cls)
                net.factor=torch.eye(2048)
                return Session(rt, Words(), Path(tmp), "reader", reader=net)
            old=open_stream(RawReader)
            old.execute("/teach bird color blue blue !")
            saved=old.open_bank().dumps()
            app=open_stream(Reader)
            self.assertEqual(len(saved), STATE_BYTES)
            self.assertEqual(app.open_bank().dumps(),saved)
            self.assertEqual(app.execute("/query bird color")["text"],"blue blue !")
            self.assertEqual(app.open_bank().dumps(),saved)
            self.assertEqual(app.execute("/replace bird color red")["status"],"replaced")
            app.execute("/reset")
            self.assertEqual(old.execute("/query bird color")["text"],"red")
            app.execute("/rollback")
            self.assertEqual(old.open_bank().dumps(),saved)

    def test_reserved_punctuation_remains_rejected(self):
        class Reserved:
            def encode(self,s):
                return {" bird":[100], " color":[101], " red?":[102,30], " red.":[102,13],
                        " red,":[102,11], " red:":[102,25]}[s]
        for mark in "?.,:":
            with self.assertRaises(ValueError):
                parse("/teach bird color red"+mark,Reserved())
