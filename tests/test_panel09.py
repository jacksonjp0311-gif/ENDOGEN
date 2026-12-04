import json
from pathlib import Path
import tempfile
import unittest

from endogen.context09 import route
from endogen.scope08 import Clarify
from tools.panel09 import schedule
from tools.smoke09 import boundary, fresh


class Panel(unittest.TestCase):
    def test_routes(self):
        seen = set()
        for phase in ("before", "after"):
            for g, case, line in schedule(phase):
                self.assertNotIn((g,case), seen)
                seen.add((g,case))
                if case in ("conditional","unclear"):
                    with self.assertRaises(Clarify):
                        route(line, True)
                    continue
                cmd, lead = route(line, True)
                self.assertEqual(bool(lead), case in ("use","retained","sibling","absent"))
                if case in ("latest","initial","use","absent","cross"):
                    owner = 1-g if case == "cross" else g
                    self.assertEqual(cmd, "/query " + ("favorite snack","lake venue")[owner])
                if case == "general":
                    self.assertEqual(cmd, "/chat " + line)
        self.assertEqual(len(seen), 50)

    def test_handoff_and_reuse_guards(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            self.assertEqual(boundary(p,False), [])
            for name in ("a","b"):
                (p/(name+".lock")).touch()
                (p/(name+".bank")).write_bytes(bytes(1031449))
            self.assertEqual(len(boundary(p,True)), 2)
            with self.assertRaises(ValueError):
                boundary(p, False)
            (p/"transcript").touch()
            with self.assertRaises(ValueError):
                boundary(p, True)
            fresh(p)
            sub = p/"evidence"/"old"
            sub.mkdir(parents=True)
            (sub/"trace.jsonl").write_text(json.dumps(dict(line="What snack do I like best?")))
            with self.assertRaises(ValueError):
                fresh(p)
