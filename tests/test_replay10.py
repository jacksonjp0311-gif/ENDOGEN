"""Independent validation checks. No model or live state."""
import unittest
from tools.replay10 import event_cost, paired, quality, transition, baseline_routes, reference
from tools.panel10 import schedule


class Recount(unittest.TestCase):
    def test_grouped_intervals(self):
        self.assertEqual(paired([-3,1,2])["descriptive95"],[-3,2])
        self.assertEqual(paired([1,1,1])["descriptive95"],[1,1])
        with self.assertRaises(ValueError):
            paired([1]*15)

    def test_unobserved_conditional_cost(self):
        result = event_cost([dict(active=False,excess=0)]*3)
        self.assertIsNone(result["conditional_worst"])
        self.assertIsNone(result["conditional_excess"])
        self.assertEqual(result["worst_observed"],0)
        result = event_cost([dict(active=True,excess=2),dict(active=True,excess=4),dict(active=False,excess=0)])
        self.assertEqual(result["conditional_worst"],4)
        self.assertEqual(result["observed_contribution"],2)
        self.assertEqual(result["conditional_excess"]*result["frequency"],2)

    def test_wrong_role_or_attribution_fails_despite_value(self):
        sentence = 'Suggested dessert from your saved assertion (unverified)  "apple tart"  (2.10 s)'
        self.assertTrue(quality(sentence,"use",0,"apple tart"))
        for bad in ("dessert","unverified","apple tart"):
            self.assertFalse(quality(sentence.replace(bad,"other"),"use",0,"apple tart"))
        self.assertFalse(quality(sentence,"latest",0,"apple tart"))

    def test_three_stream_integrity(self):
        images = [dict(bytes=515765,active="0"*64,envelope=str(i)*64) for i in range(3)]
        changed = [*images[:2],dict(images[2],envelope="a"*64)]
        with self.assertRaisesRegex(ValueError,"Stream drift"):
            transition(dict(before=images,after=changed),images,0,"latest")

    def test_do_not_execute_legacy_writes(self):
        rows = [dict(group=g,case=c,reference=reference(line)) for phase in ("before","after")
                for g,c,line in schedule(phase)]
        reference_rows = baseline_routes(rows)
        self.assertEqual(len(reference_rows),3)
        self.assertTrue(all(x["conditional_write"] and x["general"] for x in reference_rows))
