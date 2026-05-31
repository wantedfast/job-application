from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class ATSDetection:
    ats_type: str
    confidence: float
    reason: str


def detect_ats(url: str, html: str = "") -> ATSDetection:
    haystack = f"{url}\n{html}".lower()
    parsed = urlparse(url)
    host = parsed.netloc.lower()

    rules = [
        ("greenhouse", ("boards.greenhouse.io", "greenhouse.io", "greenhouse recruiting")),
        ("lever", ("jobs.lever.co", "lever.co", "lever application")),
        ("ashby", ("ashbyhq.com", "jobs.ashbyhq.com", "ashby")),
        ("workday", ("myworkdayjobs.com", "workdayjobs.com", "workday")),
        ("smartrecruiters", ("smartrecruiters.com", "smartrecruiters")),
        ("icims", ("icims.com", "icims")),
        ("jobvite", ("jobvite.com", "jobvite")),
        ("bamboohr", ("bamboohr.com", "bamboohr")),
        ("successfactors", ("successfactors.com", "success factors")),
    ]

    for ats_type, markers in rules:
        for marker in markers:
            if marker in haystack:
                confidence = 0.98 if marker in host else 0.86
                return ATSDetection(ats_type=ats_type, confidence=confidence, reason=f"Matched marker: {marker}")

    return ATSDetection(ats_type="generic", confidence=0.35, reason="No known ATS marker matched")
