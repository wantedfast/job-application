from __future__ import annotations

from textwrap import dedent

from job_apply_agent.applicant.profile import ApplicantBundle
from job_apply_agent.ats.detector import ATSDetection


def build_apply_task(url: str, detection: ATSDetection, applicant: ApplicantBundle, dry_run: bool) -> str:
    ats_note = _ats_specific_note(detection.ats_type)
    profile_summary = applicant.safe_summary()
    resume_line = (
        f"Resume file available for upload: {applicant.resume_path}"
        if applicant.resume_path
        else "No resume file was provided. Do not attempt resume upload."
    )

    mode_line = (
        "This is a dry run: do not open a browser; produce a concise plan/report only."
        if dry_run
        else "Use the browser to prepare the application, but stop before final submission."
    )

    return dedent(
        f"""
        You are preparing a job application for human review.

        Target URL:
        {url}

        Detected ATS:
        - type: {detection.ats_type}
        - confidence: {detection.confidence:.2f}
        - reason: {detection.reason}

        Mode:
        {mode_line}

        Applicant profile and answer bank:
        {profile_summary}

        Files:
        {resume_line}

        ATS guidance:
        {ats_note}

        Strict rules:
        - Do not fabricate experience, education, credentials, authorization, or salary history.
        - Fill only fields supported by the profile or answer bank.
        - For resume-specific questions, use only facts available in the provided resume file or extracted profile.
        - Do not answer EEOC, demographic, disability, veteran, self-identification, legal signature,
          certification, or final attestation fields unless explicitly present in the answer bank.
        - Do not bypass CAPTCHA, 2FA, login protection, bot checks, or platform restrictions.
        - Do not click final submit, submit application, certify, sign, or complete application.
        - Stop when the application is ready for human review, or when an uncertain required field blocks progress.

        Final response requirements:
        - State whether the application is ready for human review.
        - List fields filled.
        - List fields skipped or needing review.
        - List the resume uploaded, if any.
        - Include the current URL and any blocker.
        """
    ).strip()


def _ats_specific_note(ats_type: str) -> str:
    notes = {
        "greenhouse": (
            "Greenhouse applications usually include name, email, phone, resume upload, "
            "LinkedIn/website, and custom questions. Stop before 'Submit Application'."
        ),
        "lever": (
            "Lever applications usually include name, email, phone, resume, links, additional information, "
            "and voluntary self-identification sections. Avoid voluntary demographic sections by default."
        ),
        "ashby": (
            "Ashby applications are dynamic and may include structured questions. Fill obvious fields only "
            "and stop on uncertainty."
        ),
        "workday": (
            "Workday is assisted mode. Stop for account creation, login, CAPTCHA, multi-page profile import, "
            "or repeated employment/education sections."
        ),
        "generic": (
            "Unknown career page. Explore cautiously, fill obvious fields only, and stop before any irreversible action."
        ),
    }
    return notes.get(ats_type, notes["generic"])
