import argparse
import unittest

from job_apply_agent.main import run_apply_url


class MainGuardsTest(unittest.TestCase):
    def test_refuses_live_run_with_example_profile(self):
        args = argparse.Namespace(
            dry_run=False,
            profile="profiles/user_profile.example.yaml",
            answers="profiles/answers.example.yaml",
            resume=None,
            url="https://boards.greenhouse.io/example/jobs/123",
            model="gpt-5.4-mini",
            headless=True,
            max_steps=1,
            out_dir="outputs",
            db="data/applications.sqlite",
        )
        with self.assertRaises(SystemExit):
            run_apply_url(args)


if __name__ == "__main__":
    unittest.main()
