import io
import json
import tempfile
import unittest
from types import SimpleNamespace
import torch
from endogen.cli import dispatch, run
from endogen.engine import Session
from endogen.reader import RawReader
from endogen.state import STATE_BYTES


class Words:
    end = set()
    words = ("bird","color","size","lake","green","blue","!","red","gold","tree","bench")

    def encode(self, text):
        return [self.words.index(w)+1 for w in text.strip().split()]

    def decode(self, ids):
        return " ".join(self.words[i-1] for i in ids)


class Fake:
    model_sha256 = library_sha256 = "fixture"

    def __init__(self):
        self.base = SimpleNamespace(config=SimpleNamespace(eps=1e-6),output_norm=torch.ones(2048))
        self.head_weight = torch.zeros(6200,2048)
        self.head_weight[:16] = torch.eye(16,2048)
        self.base.embed = lambda ids: self.head_weight[ids]
        self.seen = []

    def residuals(self, rows):
        self.seen.extend(rows)
        h = torch.zeros(len(rows),2048)
        h[:,100] = 10.
        h[:,11] = .01
        return h

    def head(self, h):
        return (h * (h.square().mean(1,keepdim=True)+1e-6).rsqrt()) @ self.head_weight.T


class Flow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.rt = Fake()
        reader = RawReader.__new__(RawReader)
        reader.factor = torch.eye(2048)
        self.open = lambda name: Session(self.rt,Words(),self.temp.name,name,reader=reader,tokens=1)
        self.app = self.open("alpha")

    def test_interactive_json_order_isolation_and_forget(self):
        lines = ["/teach bird color blue blue !", "/reset", "/query bird color", "/replace bird color red",
                 "/query bird color", "/rollback", "/query bird color", "/forget bird color",
                 "/query bird color", "tree", "/quit"]
        sink = io.StringIO()
        self.assertEqual(run(self.app, io.StringIO("\n".join(lines)), sink, machine=True), 0)
        answers = list(map(json.loads,sink.getvalue().splitlines()))
        self.assertEqual([answers[i]["text"] for i in (2,4,6,9)],["blue blue !","red","blue blue !","bench"])
        self.assertEqual([step["stop"] for step in answers[2]["steps"]],[False,False,True])
        self.assertEqual(answers[8]["status"], "abstain")
        self.assertEqual(self.app.disk.footprint(), STATE_BYTES+81)
        self.assertEqual(dispatch(self.app, "/rollback")["status"], "error")
        self.assertTrue(all(len(q)<=7 for q in self.rt.seen))

    def test_reopen_missing_reserved_truncation(self):
        self.app.execute("/teach bird color red")
        before = self.app.open_bank().dumps()
        self.assertEqual(self.open("beta").execute("/query bird color")["status"],"abstain")
        self.assertEqual(self.open("alpha").execute("/query bird color")["text"],"red")
        for line in ("/teach bird color blue", "/replace lake color blue", "/replace bird color red red red red red",
                     "/replace bird color", "/query bird color extra", "/forget lake color", "/unknown"):
            self.assertIn(dispatch(self.app,line)["status"],("error","rejected"))
            self.assertEqual(before,self.app.open_bank().dumps())
        self.assertEqual(self.app.execute("/query bird size")["status"],"abstain")

    def test_plain_text_never_reads_state(self):
        self.app.open_bank = lambda: self.fail("unexpected bank access")
        self.assertFalse(self.app.execute("bird color")["active"])
        self.assertEqual(self.rt.seen,[(1,2)])

    def test_structural_stop_at_full_occupancy(self):
        # Exercise the deployed signal on a real 61-column numerical bank.
        from endogen.reader import stop_signal
        m = self.app.open_bank()
        gen=torch.Generator().manual_seed(624)
        for i in range(16):
            n=4 if i<15 else 1
            u=torch.nn.functional.normalize(torch.randn(n,62,generator=gen),dim=1)
            v=torch.randn(n,2049,generator=gen)
            v[:,-1]=-1
            v[-1,-1]=1
            if i==0:
                q=(6171,1,2002,2,869)
                tag,k,r=m._features(q,(1,3,()))
                u=torch.cat([m.core.address(k,r,p) for p in range(n)])
            else:
                tag=i
            self.assertEqual(m.bank.write(tag,u,v),"ok")
        m._publish(m.bank,set())
        self.assertEqual(m.bank.n,61)
        self.assertEqual([stop_signal(m,q,p,True,1.) for p in range(4)],[-1.,-1.,-1.,1.])
