import tempfile
import unittest
from pathlib import Path

from endogen import context09, intent10, scope08
from tools.panel10 import schedule
from tools.smoke10 import boundary, fresh


class Panel(unittest.TestCase):
    def test_independent_addresses(self):
        pairs = ("favorite dessert","cedar venue","favorite game")
        seen = set()
        for phase in ("before","after"):
            for g,c,line in schedule(phase):
                self.assertNotIn((g,c),seen)
                seen.add((g,c))
                if c in ("conditional","unclear"):
                    with self.assertRaises(scope08.Clarify):
                        intent10.route(line,True)
                    continue
                cmd, label = intent10.route(line, True)
                if c in ("initial","latest","use","absent","cross"):
                    self.assertEqual(cmd,"/query "+pairs[(g+int(c=="cross"))%3])
                if c == "latest":
                    self.assertEqual(context09.route(line,True),(cmd,None))
                if c == "general":
                    self.assertEqual(cmd,"/chat "+line)
                self.assertEqual(bool(label),c in ("use","absent","retained","sibling"))
        self.assertEqual(len(seen),78)

    def test_three_stream_handoff_and_freshness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(boundary(root,False),[])
            for g in range(3):
                (root/f"{g}.bank").write_bytes(bytes([g])*1031449)
                (root/f"{g}.lock").touch()
            self.assertEqual(len(set(boundary(root,True))),3)
            (root/"chat").touch()
            with self.assertRaises(ValueError):
                boundary(root, True)
            fresh(root)
            p = root/"evidence"/"old"
            p.mkdir(parents=True)
            (p/"trace.jsonl").write_text('{"line":"Which dessert do I usually pick?"}')
            with self.assertRaises(ValueError):
                fresh(root)
