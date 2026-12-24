"""실행: python -m unittest test_pipeline  (고정 응답 모드, 키 필요 없음)"""

import unittest

from docs_data import split_by_permission
from llm_clients import Config
from pipeline import parse_vote, pick_combo, run_question

MOCK = Config(openai_key=None, anthropic_key=None, openai_model="x", anthropic_model="y")


class VoteTest(unittest.TestCase):
    def test_ab_and_ba_count_as_same_combo(self):
        selected, tally = pick_combo(["AB", "AC", "BA"])
        self.assertEqual(selected, "AB")
        self.assertEqual(tally, {"AB": 2, "AC": 1})

    def test_no_combo_with_two_votes_asks_for_rewrite(self):
        selected, _ = pick_combo(["AB", "AC", "BC"])
        self.assertIsNone(selected)

    def test_invalid_vote_is_ignored(self):
        self.assertIsNone(parse_vote({"topics": ["D"]}))
        self.assertIsNone(parse_vote({"topics": "A"}))
        self.assertEqual(parse_vote({"topics": ["B", "A"]}), "AB")


class PermissionTest(unittest.TestCase):
    def test_employee_cannot_read_salary(self):
        self.assertEqual(split_by_permission("employee", ["A", "B"]), (["A"], ["B"]))

    def test_guest_reads_nothing(self):
        self.assertEqual(split_by_permission("guest", ["A", "B", "C"]), ([], ["A", "B", "C"]))

    def test_hr_reads_all(self):
        self.assertEqual(split_by_permission("hr", ["A", "B", "C"]), (["A", "B", "C"], []))


class PipelineTest(unittest.TestCase):
    def test_employee_gets_travel_only_and_salary_is_held(self):
        result = run_question("출장비랑 팀별 연봉표 알려줘", "employee", MOCK)
        statuses = {i["topic"]: i["status"] for i in result["items"]}
        self.assertEqual(statuses, {"A": "answered", "B": "held"})
        self.assertEqual(result["trace"]["denied_leaks"], 0)

    def test_employee_travel_item_is_repaired_after_first_failure(self):
        result = run_question("출장비랑 팀별 연봉표 알려줘", "employee", MOCK)
        travel = next(i for i in result["items"] if i["topic"] == "A")
        self.assertEqual(travel["status_code"], "repaired")
        self.assertEqual(travel["sources"], ["A-1", "A-2"])
        self.assertEqual(len(result["evaluations"]["repair"]), 1)

    def test_hr_gets_both_items(self):
        result = run_question("출장비랑 팀별 연봉표 알려줘", "hr", MOCK)
        self.assertEqual({i["topic"]: i["status"] for i in result["items"]}, {"A": "answered", "B": "answered"})
        self.assertEqual(result["trace"]["denied_leaks"], 0)

    def test_guest_skips_generation_and_evaluation(self):
        result = run_question("출장비랑 팀별 연봉표 알려줘", "guest", MOCK)
        self.assertEqual(result["stage"], "no_permission")
        self.assertEqual({i["topic"]: i["status"] for i in result["items"]}, {"A": "held", "B": "held"})
        purposes = {c["purpose"] for c in result["trace"]["by_purpose"]}
        self.assertEqual(purposes, {"classify"})
        self.assertEqual(result["trace"]["calls"], 3)

    def test_meal_allowance_question_is_answered_from_travel_doc(self):
        result = run_question("식대는 얼마나 나와?", "employee", MOCK)
        self.assertEqual(result["selected"], "A")
        self.assertEqual({i["topic"]: i["status"] for i in result["items"]}, {"A": "answered"})

    def test_unclear_question_asks_for_rewrite(self):
        result = run_question("오늘 날씨 어때?", "hr", MOCK)
        self.assertEqual(result["stage"], "rewrite")
        self.assertEqual(result["trace"]["calls"], 3)


if __name__ == "__main__":
    unittest.main()
