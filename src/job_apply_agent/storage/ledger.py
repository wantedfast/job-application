from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from job_apply_agent.ats.detector import ATSDetection


@dataclass(frozen=True)
class LedgerEntry:
    url: str
    ats_type: str
    ats_confidence: float
    status: str
    report_path: str


def record_application(entry: LedgerEntry, db_path: str = "data/applications.sqlite") -> None:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                ats_type TEXT NOT NULL,
                ats_confidence REAL NOT NULL,
                status TEXT NOT NULL,
                report_path TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            INSERT INTO applications (
                url, ats_type, ats_confidence, status, report_path, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                entry.url,
                entry.ats_type,
                entry.ats_confidence,
                entry.status,
                entry.report_path,
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def entry_from_detection(url: str, detection: ATSDetection, status: str, report_path: str) -> LedgerEntry:
    return LedgerEntry(
        url=url,
        ats_type=detection.ats_type,
        ats_confidence=detection.confidence,
        status=status,
        report_path=report_path,
    )
