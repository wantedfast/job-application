from __future__ import annotations

import argparse
import concurrent.futures
import os
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]


def load_env_file(path: Path = REPO_ROOT / ".env") -> None:
    """Load simple KEY=VALUE entries without adding a runtime dependency."""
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


@dataclass(frozen=True)
class Reviewer:
    name: str
    role: str
    prompt: str


REVIEWERS = [
    Reviewer(
        name="browser_architect",
        role="Browser Automation Architect",
        prompt=(
            "Review the plan from the perspective of browser automation. "
            "Focus on Playwright/browser-use split, DOM versus vision, reliability, "
            "debuggability, and where deterministic drivers beat generic agents."
        ),
    ),
    Reviewer(
        name="ats_specialist",
        role="ATS Integration Specialist",
        prompt=(
            "Review the plan from the perspective of ATS integrations. "
            "Focus on Greenhouse, Lever, Ashby, Workday, generic company career pages, "
            "form-field mapping, resume upload, and practical implementation order."
        ),
    ),
    Reviewer(
        name="safety_reviewer",
        role="Safety and Policy Reviewer",
        prompt=(
            "Review the plan from the perspective of safety, legal accuracy, platform limits, "
            "PII handling, sponsorship/authorization questions, EEOC fields, and final submission guards."
        ),
    ),
    Reviewer(
        name="product_engineer",
        role="Product Engineer",
        prompt=(
            "Review the plan from the perspective of product usefulness and MVP scope. "
            "Focus on CLI workflow, user review experience, logging, ledgers, retries, and what to build first."
        ),
    ),
]


OFFLINE_RESPONSES = {
    "browser_architect": """
The architecture should keep browser-use as a fallback, not the first path. Known ATS pages should use deterministic Playwright selectors because they are faster, cheaper, and easier to debug. The generic agent loop is valuable for unknown pages, but it must run with max action limits, page snapshots, and a stop-before-submit rule.

The plan should explicitly capture both DOM snapshots and screenshots after every meaningful action. DOM gives reproducibility, screenshots explain what the user saw. The main risk is letting a generic agent continue after navigation or dynamic DOM changes without re-observing the page.

Recommendation: implement a BrowserSession abstraction that can expose both raw Playwright page access and browser-use Agent access over the same browser profile.
""".strip(),
    "ats_specialist": """
Start with external ATS URLs before LinkedIn discovery. Greenhouse and Lever are the right first two drivers because they are common and comparatively stable. Ashby can come next. Workday should be treated as assisted mode because account creation, multi-page flows, and repeated profile sections make full automation brittle.

The most important object is not the agent; it is the ApplicationForm schema. Every driver and generic agent should produce the same form representation: fields, labels, options, required flags, current values, and confidence.

Recommendation: v0.1 should accept a Greenhouse or Lever URL directly, fill basic identity fields, upload a resume, map common questions, and stop before final submit.
""".strip(),
    "safety_reviewer": """
The plan needs hard guards around irreversible actions. Final submit, certify, signature, consent, and legal attestation buttons should require explicit human confirmation. The system should not answer EEOC/self-identification fields unless the user has provided explicit preferences.

Sensitive data should be separated from normal prompts where possible. The agent should use placeholders or scoped sensitive_data for secrets and personal details. Logs must avoid dumping phone numbers, emails, full resumes, or API keys into plaintext unless the user intentionally enables full trace mode.

Recommendation: make review_before_submit the only default mode. Auto-submit can be a future feature, but it should not exist in the MVP.
""".strip(),
    "product_engineer": """
The MVP should avoid solving LinkedIn search, all ATS platforms, and resume tailoring at once. The first useful product is: given one ATS URL and a profile, prepare the application up to the final submit button and produce a review report.

The CLI should expose three commands: apply-url, review, and history. Discovery can come later. The ledger should be designed from day one because it prevents duplicate applications and gives you eval fixtures from real failures.

Recommendation: build a dry-run report first. The report should show fields filled, fields skipped, confidence, resume used, screenshots, and next action required from the user.
""".strip(),
}


def call_openai(model: str, system: str, user: str) -> str:
    """Use OpenAI if installed/configured; otherwise fail with a helpful message."""
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Install the OpenAI SDK first: python -m pip install openai") from exc

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return response.output_text


def review_with_agent(reviewer: Reviewer, plan: str, model: str | None, offline: bool) -> tuple[str, str]:
    if offline:
        return reviewer.name, OFFLINE_RESPONSES[reviewer.name]

    system = (
        f"You are {reviewer.role}. Be concrete and critical. "
        "Return: strengths, risks, concrete changes, and recommended MVP sequence. "
        "Do not be polite fluff; optimize for engineering usefulness."
    )
    user = f"{reviewer.prompt}\n\nTECHNICAL PLAN:\n{plan}"
    assert model is not None
    return reviewer.name, call_openai(model, system, user)


def synthesize(plan: str, reviews: dict[str, str], model: str | None, offline: bool) -> str:
    joined = "\n\n".join(f"## {name}\n{body}" for name, body in reviews.items())
    if not offline:
        system = (
            "You are the final synthesizer. Merge multiple expert reviews into one "
            "clear technical decision. Preserve disagreements when useful. "
            "Return a concise final architecture, MVP order, risks, and immediate next steps."
        )
        user = f"ORIGINAL PLAN:\n{plan}\n\nREVIEWS:\n{joined}"
        assert model is not None
        return call_openai(model, system, user)

    return f"""
# Multi-Agent Review: Job Application Agent

## Final Decision

Use a hybrid architecture:

- Deterministic Playwright drivers for known ATS platforms.
- browser-use as the generic fallback for unknown company career pages.
- LLMs for field interpretation, answer mapping, and review summaries.
- SQLite ledger, screenshots, and HTML snapshots from day one.
- Human confirmation before final submission.

## Consensus

All reviewers agree that the repo should not start as a fully autonomous browser agent. The right design is controlled automation with agentic fallback. The browser agent is useful precisely where the page is unfamiliar, but known ATS flows should become boring deterministic code.

## Recommended MVP

1. `apply-url` accepts a direct Greenhouse or Lever URL.
2. Load `user_profile.yaml`, `answers.yaml`, and resume file.
3. Detect ATS type from URL and HTML.
4. Read the application form into a normalized schema.
5. Fill high-confidence fields.
6. Upload resume.
7. Stop before final submit.
8. Write a review report with screenshots, filled fields, skipped fields, confidence, and next action.

## Add Later

- LinkedIn discovery and external apply link extraction.
- Ashby driver.
- Workday assisted mode.
- Generic browser-use fallback for unknown websites.
- Batch review console.
- Evals from failed real applications.

## Main Risks

- Generic agents can mis-click or continue after page changes.
- Workday-style flows are too brittle for early automation.
- Legal/sensitive fields must not be guessed.
- Logs can accidentally leak PII if not designed carefully.
- Auto-submit should not be in MVP.

## Immediate Next Build Step

Create these modules first:

```text
browser/session.py
ats/detector.py
ats/base.py
ats/greenhouse.py
applicant/profile.py
applicant/answers.py
policy/submit_guard.py
storage/ledger.py
main.py
```

The first demo should prepare one Greenhouse application up to the submit button and produce a local review report.

## Raw Reviews

{joined}
""".strip()


def main() -> None:
    load_env_file()

    parser = argparse.ArgumentParser(description="Run a tiny multi-agent technical review.")
    parser.add_argument("--plan", default="docs/technical_plan.md", help="Path to the technical plan markdown.")
    parser.add_argument("--out", default="outputs/multi_agent_review.md", help="Output markdown path.")
    parser.add_argument("--model", default=os.environ.get("OPENAI_MODEL", "gpt-5.4-mini"))
    parser.add_argument("--offline", action="store_true", help="Use built-in deterministic reviewer notes.")
    args = parser.parse_args()

    plan_path = Path(args.plan)
    out_path = Path(args.out)
    plan = plan_path.read_text(encoding="utf-8")

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(REVIEWERS)) as executor:
        futures = [
            executor.submit(review_with_agent, reviewer, plan, args.model, args.offline)
            for reviewer in REVIEWERS
        ]
        reviews = dict(future.result() for future in concurrent.futures.as_completed(futures))

    final = synthesize(plan, reviews, args.model, args.offline)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(final + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
