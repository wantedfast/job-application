import unittest

from job_apply_agent.applicant.resume_parser import profile_from_resume_text


class ResumeParserTest(unittest.TestCase):
    def test_extracts_basic_identity(self):
        profile = profile_from_resume_text(
            """
            Ada Lovelace
            ada@example.com | +1 415 555 0100 | San Francisco, CA
            https://www.linkedin.com/in/ada
            https://github.com/ada
            Python Machine Learning PyTorch
            """
        )
        self.assertEqual(profile["identity"]["first_name"], "Ada")
        self.assertEqual(profile["identity"]["last_name"], "Lovelace")
        self.assertEqual(profile["identity"]["email"], "ada@example.com")
        self.assertIn("415", profile["identity"]["phone"])
        self.assertIn("linkedin.com/in/ada", profile["links"]["linkedin"])
        self.assertIn("Python", profile["resume"]["skills"])


if __name__ == "__main__":
    unittest.main()
