# Multi-Agent Review

This document captures the current design-review consensus for the job application agent.

## Final Decision

Use a hybrid architecture:

- Deterministic Playwright-style drivers for known ATS platforms when reliability matters.
- `browser-use` as the generic fallback for unknown company career pages.
- LLMs for field interpretation, answer mapping, and review summaries.
- SQLite ledger, screenshots, and HTML snapshots from day one.
- Human confirmation before final submission.

## Consensus

The repo should not start as a fully autonomous browser agent. The right design is controlled automation with agentic fallback. The browser agent is useful where the page is unfamiliar, while common ATS flows should become predictable business logic over time.

## Recommended MVP

1. `apply-url` accepts a direct Greenhouse or Lever URL.
2. Load `user_profile.yaml`, `answers.yaml`, and resume file.
3. Detect ATS type from URL and HTML.
4. Build a strict `browser-use` task.
5. Fill high-confidence fields.
6. Upload resume.
7. Stop before final submit.
8. Write a review report with screenshots, filled fields, skipped fields, confidence, and next action.

## Add Later

- LinkedIn discovery and external apply link extraction.
- Ashby driver.
- Workday assisted mode.
- Generic `browser-use` fallback hardening for unknown websites.
- Batch review console.
- Evals from failed real applications.

## Main Risks

- Generic agents can mis-click or continue after page changes.
- Workday-style flows are too brittle for early automation.
- Legal/sensitive fields must not be guessed.
- Logs can accidentally leak PII if not designed carefully.
- Auto-submit should not be in MVP.
