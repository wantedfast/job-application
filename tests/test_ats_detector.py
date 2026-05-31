import unittest

from job_apply_agent.ats.detector import detect_ats


class ATSDetectorTest(unittest.TestCase):
    def test_detects_greenhouse_from_url(self):
        result = detect_ats("https://boards.greenhouse.io/example/jobs/123")
        self.assertEqual(result.ats_type, "greenhouse")
        self.assertGreater(result.confidence, 0.9)

    def test_detects_lever_from_url(self):
        result = detect_ats("https://jobs.lever.co/example/abc")
        self.assertEqual(result.ats_type, "lever")

    def test_unknown_is_generic(self):
        result = detect_ats("https://example.com/careers/job-1")
        self.assertEqual(result.ats_type, "generic")


if __name__ == "__main__":
    unittest.main()
