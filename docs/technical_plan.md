# Technical Plan

## Goal

Build a personal job application assistant that can start from a job URL, open the company application page or ATS page, fill the application using the user's profile and resume, stop before final submission, and produce a review report.

## Architecture

- Use Playwright or direct browser control for deterministic automation.
- Use browser-use as a generic fallback for unknown websites.
- Use known ATS drivers for common systems such as Greenhouse, Lever, Ashby, and eventually Workday assisted mode.
- Use LLMs for job parsing, field interpretation, answer mapping, and final review summaries.
- Use SQLite for application history, duplicate detection, and step logs.
- Capture screenshots and HTML snapshots for every application attempt.

## Proposed Flow

1. User provides a LinkedIn job URL, a company careers URL, or direct ATS URL.
2. Browser opens the URL using a persistent profile if login is needed.
3. If starting from LinkedIn, find the external apply URL and navigate to it.
4. Detect ATS type using URL and HTML rules.
5. If known ATS, route to the specific driver.
6. If unknown ATS or driver fails, use browser-use generic agent.
7. Normalize visible form fields into an application form schema.
8. Map fields to the user profile and answer bank.
9. Fill high-confidence fields.
10. Pause for unknown, sensitive, or low-confidence fields.
11. Upload the selected resume.
12. Stop before final submit.
13. Save review report, screenshots, filled fields, skipped fields, and status.

## Main Modules

```text
browser/session.py
browser/browser_use_runner.py
discovery/linkedin.py
discovery/apply_link.py
ats/detector.py
ats/base.py
ats/greenhouse.py
ats/lever.py
ats/ashby.py
ats/workday.py
ats/generic.py
applicant/profile.py
applicant/answers.py
applicant/documents.py
llm/field_mapper.py
policy/submit_guard.py
policy/risk_guard.py
storage/ledger.py
main.py
```

## Safety Defaults

- Do not bypass CAPTCHA or account protection.
- Do not fabricate experience, education, work authorization, or credentials.
- Do not auto-answer EEOC/self-identification fields unless explicit user preferences exist.
- Do not click final submit without human confirmation.
- Redact sensitive data from normal logs.

## MVP Proposal

Version 0.1:

- Accept a direct ATS URL.
- Support Greenhouse and Lever detection.
- Fill basic profile fields.
- Upload resume.
- Map common questions from `answers.yaml`.
- Stop before final submit.
- Write a review report.

Version 0.2:

- Add LinkedIn external apply link extraction.
- Add application ledger and duplicate detection.

Version 0.3:

- Add Ashby driver.
- Add browser-use generic fallback for unknown websites.

Version 0.4:

- Add Workday assisted mode.
- Add batch discovery and review console.
