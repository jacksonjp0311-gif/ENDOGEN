"""Offline receipt and denominator regressions."""
import unittest
from tools.replay09 import event_cost, handoff, routing, transition, check_intent


class Evidence(unittest.TestCase):
    def test_zero_errors_do_not_identify_cost(self):
        x = event_cost([dict(active=False, excess=0)])
        self.assertIsNone(x["conditional_excess"])
        self.assertEqual(x["observed_contribution"], 0)
        x = event_cost([dict(active=True, excess=d) for d in (-2,5)]+[dict(active=False, excess=0)])
        self.assertEqual(x["frequency"]*x["conditional_excess"], x["observed_contribution"])
        self.assertEqual(x["observed_contribution"], 1)

    def test_intent_is_separate_from_accuracy(self):
        x = routing([dict(active=True,relevant=True), dict(active=True,relevant=False),
                     dict(active=False,relevant=True), dict(active=False,relevant=True)])
        self.assertEqual((x["precision"],x["recall"]), (.5,1/3))
        self.assertIsNone(routing([dict(active=False,relevant=True)])["precision"])
        r = dict(source="remembered_assertion", active=True, intent="direct")
        check_intent(r,"latest",0)
        with self.assertRaises(ValueError):
            check_intent(r,"use",0)

    def test_reject_interleaved_or_missing_exit(self):
        x = dict(kind="exit",phase="before",incoming=[],elapsed=3,exit_code=0)
        y = dict(kind="start",phase="after",elapsed=4)
        images = [dict(bytes=1031449,envelope=str(i)) for i in range(2)]
        handoff(x,y,images)
        for bad in (dict(x,exit_code=1),dict(x,elapsed=4),dict(x,kind="closed")):
            with self.assertRaises(ValueError):
                handoff(bad,y,images)

    def test_unrelated_envelope_change_detected(self):
        images = [dict(bytes=1031449,active="0"*64,envelope=str(i)*64) for i in range(2)]
        transition(dict(before=images,after=images),images,0,"latest")
        altered = [images[0], dict(images[1],envelope="2"*64)]
        with self.assertRaisesRegex(ValueError, "Stream drift"):
            transition(dict(before=images,after=altered),images,0,"latest")
