"""Deterministic checks of the conversational boundary without model or bank access."""
import unittest

from endogen import context09, intent10, scope08
from tools.panel09 import schedule


class Intent(unittest.TestCase):
    def test_old_registered_requests_keep_their_decisions(self):
        for phase in ("before", "after"):
            for group, case, line in schedule(phase):
                with self.subTest(group=group, case=case):
                    try:
                        old = context09.route(line, True)
                    except scope08.Clarify:
                        with self.assertRaises(scope08.Clarify):
                            intent10.route(line, True)
                    else:
                        self.assertEqual(intent10.route(line, True), old)

    def test_one_address_for_direct_and_task_requests(self):
        for key, direct, task, lead in (
            ("favorite meal", "Which meal do I usually order?",
             "I'm ordering a meal. What would you recommend for me?", "Suggested meal"),
            ("grove venue", "Where is the meeting for project Grove?",
             "I am sending invitations for project grove. Which venue should I list?",
             "Suggested meeting place"),
        ):
            self.assertEqual(intent10.route(direct, True), ("/query " + key, None))
            self.assertEqual(intent10.route(task, True), ("/query " + key, lead))
            self.assertEqual(intent10.route(task, False), (task, None))

    def test_reproduced_historical_write_errors(self):
        for line, old in (
            ("Update my favorite snack to cake I think.", "/replace favorite snack cake I think"),
            ("Remember that my favorite snack is apparently cake.",
             "/teach favorite snack apparently cake"),
            ("Forget the venue of project someone.", "/forget someone venue"),
        ):
            with self.subTest(line=line):
                self.assertEqual(context09.route(line, True), (old, None))
                with self.assertRaises(scope08.Clarify):
                    intent10.route(line, True)

    def test_only_definite_natural_instructions_pass(self):
        for line in ("Correct my favorite meal to soup I guess.",
                     "Remember that the contact of project pine is somebody.",
                     "Forget the contact of project them.",
                     "Update the venue of project pine to possibly town hall.",
                     "Correct my favorite meal to Cake I-THINK!"):
            with self.subTest(line=line), self.assertRaises(scope08.Clarify):
                intent10.route(line, True)
        edit = "Correct my favorite meal to sweet potato."
        self.assertEqual(intent10.route(edit, True), ("/replace favorite meal sweet potato", None))
        self.assertEqual(intent10.route(edit, False), (edit, None))
        self.assertEqual(intent10.route("Forget my favorite meal.", True),
                         ("/forget favorite meal", None))

    def test_ambiguous_address_or_missing_task_subject_requests_clarification(self):
        for line in ("Where is the meeting?", "Which venue should I list?",
                     "Which one do I usually choose?", "Who should I contact for project he?",
                     "I am sending invitations for project someone. Which venue should I list?",
                     "Where is the meeting for project favorite?", "What should I pick for it?",
                     "What would you recommend for me?"):
            with self.subTest(line=line), self.assertRaises(scope08.Clarify):
                intent10.route(line, True)

    def test_topic_without_personal_intent_and_explicit_bypass(self):
        for line in ("Name a sweet dessert.", "Which venue is open to the public?",
                     "What is a project plan?"):
            self.assertEqual(intent10.route(line, True), ("/chat " + line, None))
        for line in ("/chat Remember that my favorite snack is cake.",
                     "/chat Which venue should I list?", "/forget someone venue",
                     "/replace favorite meal apparently cake"):
            for enabled in (True, False):
                self.assertEqual(intent10.route(line, enabled), (line, None))
