import unittest

from job_apply_agent.policy.submit_guard import contains_final_submit_intent


class SubmitGuardTest(unittest.TestCase):
    def test_detects_final_submit_text(self):
        self.assertTrue(contains_final_submit_intent("Click Submit Application to finish"))

    def test_allows_non_final_text(self):
        self.assertFalse(contains_final_submit_intent("Click Next to continue"))


if __name__ == "__main__":
    unittest.main()
