import sqlite3
import tempfile
import unittest
from pathlib import Path

from job_apply_agent.storage.ledger import LedgerEntry, record_application


class LedgerTest(unittest.TestCase):
    def test_records_application(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            db_path = str(Path(tmp) / "applications.sqlite")
            record_application(
                LedgerEntry(
                    url="https://boards.greenhouse.io/example/jobs/123",
                    ats_type="greenhouse",
                    ats_confidence=0.98,
                    status="dry_run",
                    report_path="outputs/review.md",
                ),
                db_path=db_path,
            )
            conn = sqlite3.connect(db_path)
            try:
                row = conn.execute("SELECT url, ats_type, status FROM applications").fetchone()
            finally:
                conn.close()
        self.assertEqual(row, ("https://boards.greenhouse.io/example/jobs/123", "greenhouse", "dry_run"))


if __name__ == "__main__":
    unittest.main()
