from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from job_apply_agent.ats.detector import ATSDetection


@dataclass(frozen=True)
class ReportInput:
    url: str
    detection: ATSDetection
    task: str
    dry_run: bool
    browser_result: str | None
    screenshot_paths: list[str]


def write_review_report(report: ReportInput, output_dir: str = "outputs") -> Path:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = out_dir / f"review_{timestamp}.md"
    path.write_text(_render_report(report), encoding="utf-8")
    return path


def _render_report(report: ReportInput) -> str:
    screenshots = "\n".join(f"- `{p}`" for p in report.screenshot_paths) or "- None"
    browser_result = report.browser_result or "Dry run only. Browser was not launched."
    return f"""# Job Application Review

## Target

- URL: {report.url}
- ATS: {report.detection.ats_type}
- Detection confidence: {report.detection.confidence:.2f}
- Detection reason: {report.detection.reason}
- Dry run: {report.dry_run}

## Browser Result

{browser_result}

## Screenshots

{screenshots}

## Generated Task

```text
{report.task}
```
"""
