from __future__ import annotations

import argparse
import os
from pathlib import Path

from job_apply_agent.applicant.profile import apply_profile_overrides, load_applicant_bundle
from job_apply_agent.applicant.resume_parser import write_profile_from_resume
from job_apply_agent.ats.detector import detect_ats
from job_apply_agent.ats.task_templates import build_apply_task
from job_apply_agent.browser.runner import run_browser_use_task_sync
from job_apply_agent.defaults import DEFAULT_APPLY_URL, DEFAULT_PHONE, DEFAULT_RESUME_PATH
from job_apply_agent.storage.ledger import entry_from_detection, record_application
from job_apply_agent.storage.reports import ReportInput, write_review_report


DEFAULT_PROFILE = "profiles/user_profile.example.yaml"
DEFAULT_ANSWERS = "profiles/answers.example.yaml"
BROWSER_MODEL_DEFAULT = "gpt-4.1-mini"
REPO_ROOT = Path(__file__).resolve().parents[2]


def load_env_file(path: Path = REPO_ROOT / ".env") -> None:
    """Load simple KEY=VALUE entries from .env without requiring shell setup."""
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def load_local_config() -> None:
    """Load hardcoded local values from src/job_apply_agent/local_config.py if present."""
    try:
        from job_apply_agent import local_config
    except ImportError:
        return

    api_key = getattr(local_config, "OPENAI_API_KEY", "")
    model = getattr(local_config, "OPENAI_MODEL", "")
    browser_model = getattr(local_config, "BROWSER_MODEL", "")
    browser_fallback_model = getattr(local_config, "BROWSER_FALLBACK_MODEL", "")
    if api_key and "OPENAI_API_KEY" not in os.environ:
        os.environ["OPENAI_API_KEY"] = api_key
    if model and "OPENAI_MODEL" not in os.environ:
        os.environ["OPENAI_MODEL"] = model
    if browser_model and "BROWSER_MODEL" not in os.environ:
        os.environ["BROWSER_MODEL"] = browser_model
    if browser_fallback_model and "BROWSER_FALLBACK_MODEL" not in os.environ:
        os.environ["BROWSER_FALLBACK_MODEL"] = browser_fallback_model


def main() -> None:
    load_env_file()
    load_local_config()
    parser = argparse.ArgumentParser(prog="job-apply")
    subparsers = parser.add_subparsers(dest="command", required=True)

    apply_url = subparsers.add_parser("apply-url", help="Prepare a job application from an ATS or careers URL.")
    apply_url.add_argument("url")
    apply_url.add_argument("--profile", default=DEFAULT_PROFILE)
    apply_url.add_argument("--answers", default=DEFAULT_ANSWERS)
    apply_url.add_argument("--resume")
    apply_url.add_argument("--phone", help="Override applicant phone number.")
    apply_url.add_argument(
        "--profile-from-resume",
        action="store_true",
        help="Generate a profile YAML from the provided resume before running.",
    )
    apply_url.add_argument("--model", default=os.environ.get("BROWSER_MODEL", BROWSER_MODEL_DEFAULT))
    apply_url.add_argument("--headless", action="store_true")
    apply_url.add_argument("--max-steps", type=int, default=80)
    apply_url.add_argument("--dry-run", action="store_true")
    apply_url.add_argument("--out-dir", default="outputs")
    apply_url.add_argument("--db", default="data/applications.sqlite")

    run_default = subparsers.add_parser("run", help="Run the hardcoded default application target.")
    run_default.add_argument("--dry-run", action="store_true")
    run_default.add_argument("--model", default=os.environ.get("BROWSER_MODEL", BROWSER_MODEL_DEFAULT))
    run_default.add_argument("--headless", action="store_true")
    run_default.add_argument("--max-steps", type=int, default=80)
    run_default.add_argument("--out-dir", default="outputs")
    run_default.add_argument("--db", default="data/applications.sqlite")

    args = parser.parse_args()
    if args.command == "apply-url":
        run_apply_url(args)
    elif args.command == "run":
        args.url = DEFAULT_APPLY_URL
        args.resume = DEFAULT_RESUME_PATH
        args.phone = DEFAULT_PHONE
        args.profile = DEFAULT_PROFILE
        args.answers = DEFAULT_ANSWERS
        args.profile_from_resume = True
        run_apply_url(args)


def run_apply_url(args: argparse.Namespace) -> None:
    if getattr(args, "profile_from_resume", False) or (
        args.resume and Path(args.profile).name == "user_profile.example.yaml"
    ):
        args.profile = str(write_profile_from_resume(args.resume))
        print(f"Generated profile from resume: {Path(args.profile).resolve()}")

    if not args.dry_run and Path(args.profile).name == "user_profile.example.yaml":
        raise SystemExit(
            "Refusing to run a live browser flow with profiles/user_profile.example.yaml. "
            "Create a real profile file and pass it with --profile."
        )

    applicant = load_applicant_bundle(args.profile, args.answers, args.resume)
    apply_profile_overrides(applicant.profile, phone=args.phone)
    detection = detect_ats(args.url)
    task = build_apply_task(args.url, detection, applicant, dry_run=args.dry_run)

    browser_result_text: str | None = None
    screenshot_paths: list[str] = []
    if not args.dry_run:
        result = run_browser_use_task_sync(
            task,
            model=args.model,
            resume_path=applicant.resume_path,
            headless=args.headless,
            max_steps=args.max_steps,
        )
        browser_result_text = result.final_text
        screenshot_paths = result.screenshot_paths

    report_path = write_review_report(
        ReportInput(
            url=args.url,
            detection=detection,
            task=task,
            dry_run=args.dry_run,
            browser_result=browser_result_text,
            screenshot_paths=screenshot_paths,
        ),
        output_dir=args.out_dir,
    )
    status = "dry_run" if args.dry_run else "ready_for_review"
    record_application(
        entry_from_detection(args.url, detection, status=status, report_path=str(Path(report_path).resolve())),
        db_path=args.db,
    )
    print(f"ATS: {detection.ats_type} ({detection.confidence:.2f})")
    print(f"Report: {Path(report_path).resolve()}")


if __name__ == "__main__":
    main()
