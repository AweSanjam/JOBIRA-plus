import unittest
from tools.answer_rules import match_answer

YES = {"work_authorized_canada": True, "requires_sponsorship": False}


class AnswerRules(unittest.TestCase):
    def test_authorized_without_sponsorship_is_yes(self):
        q = "Are you legally authorized to work in Canada without sponsorship?"
        self.assertEqual(match_answer(q, YES), "Yes")

    def test_will_you_require_sponsorship_is_no(self):
        q = "Will you now or in the future require visa sponsorship?"
        self.assertEqual(match_answer(q, YES), "No")

    def test_requires_sponsorship_unknown_returns_none(self):
        q = "Will you now or in the future require visa sponsorship?"
        self.assertIsNone(match_answer(q, {"work_authorized_canada": True}))

    def test_unrecognised_sponsorship_wording_returns_none(self):
        self.assertIsNone(match_answer("Sponsorship?", YES))

    def test_unrelated_question_returns_none(self):
        self.assertIsNone(match_answer("How many years of Excel?", YES))


if __name__ == "__main__":
    unittest.main()
