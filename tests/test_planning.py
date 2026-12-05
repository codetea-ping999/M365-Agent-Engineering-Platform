import json
import unittest
from unittest.mock import patch

from m365_agent.__main__ import main
from m365_agent.planning import plan


class PlanningTests(unittest.TestCase):
    def test_meeting_request_is_a_proposal_with_no_execution(self):
        result = plan("会議室の予約とキャンセルを管理したい")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["kind"], "proposal")
        self.assertEqual(result["executed_actions"], [])
        self.assertTrue(result["questions"] and result["acceptance_tests"])
        self.assertTrue(result["capability_gaps"])
        self.assertTrue(all(option["status"] == "未検証" for option in result["options"]))
        self.assertTrue(any("重複" in test for test in result["acceptance_tests"]))

    def test_other_requests_and_invalid_input_do_not_fabricate_a_plan(self):
        for request in ("経費を管理したい", "会議室の清掃を管理したい", "meeting room cleaning"):
            with self.subTest(request=request):
                self.assertEqual(plan(request)["status"], "needs_clarification")
        for request in ("", " ", "x" * 2001):
            self.assertEqual(plan(request)["status"], "invalid_request")

    def test_cli_is_offline_and_rejects_real_environment(self):
        with patch("sys.argv", ["m365_agent", "plan", "meeting room booking"]), \
             patch("builtins.print") as output:
            self.assertEqual(main(), 0)
        self.assertEqual(json.loads(output.call_args.args[0])["executed_actions"], [])
        with patch("sys.argv", ["m365_agent", "plan", "会議室予約", "--environment", "prod"]), \
             patch("builtins.print") as output:
            self.assertEqual(main(), 2)
        self.assertEqual(json.loads(output.call_args.args[0])["status"], "denied")


if __name__ == "__main__":
    unittest.main()
