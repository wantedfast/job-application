import unittest

from job_apply_agent.applicant.profile import apply_profile_overrides


class ProfileOverridesTest(unittest.TestCase):
    def test_overrides_phone(self):
        profile = {"identity": {"first_name": "Wang"}}
        apply_profile_overrides(profile, phone="08038515068")
        self.assertEqual(profile["identity"]["phone"], "08038515068")


if __name__ == "__main__":
    unittest.main()
