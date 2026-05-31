# Job Apply Agent

A thin job-application business layer on top of `browser-use`.

The first version is intentionally conservative:

- Accept a direct ATS/job application URL.
- Detect the ATS type.
- Build a constrained browser-use task.
- Fill only fields supported by the user's profile and answer bank.
- Upload the selected resume when provided.
- Stop before final submission.
- Save a review report.

## Quick Start

## VS Code Debug

Open the Run and Debug panel and choose one of:

- `Job Apply: Run Default`
- `Job Apply: Dry Run Default`
- `Tests`

The debug config reads `.env`, sets `PYTHONPATH=src`, and runs the default target from `src/job_apply_agent/defaults.py`.

Default one-command run:

```powershell
.\run.bat
```

Default target is configured in `src/job_apply_agent/defaults.py`.

Dry-run the default target:

```powershell
.\run-dry.bat
```

Dry-run without opening a browser:

```powershell
$env:PYTHONPATH="src"
python -m job_apply_agent apply-url "https://boards.greenhouse.io/example/jobs/123" --dry-run
```

Run with browser-use:

```powershell
$env:PYTHONPATH="src"
python -m job_apply_agent apply-url "https://boards.greenhouse.io/example/jobs/123" --resume "C:\path\resume.pdf"
```

When `--resume` is provided and no real `--profile` is passed, the CLI extracts a profile from the PDF resume into:

```text
data/generated_profiles/<resume-name>.profile.yaml
```

You can also force this behavior:

```powershell
python -m job_apply_agent apply-url "https://boards.greenhouse.io/example/jobs/123" --resume "C:\path\resume.pdf" --profile-from-resume
```

Create a local `.env` file first:

```text
OPENAI_API_KEY=your-rotated-key
BROWSER_MODEL=gpt-4.1-mini
BROWSER_FALLBACK_MODEL=gpt-4.1-mini
```

`.env` is ignored by git. Do not paste API keys into chat or commit them to tracked files.

If you prefer a hardcoded local code file, copy:

```powershell
Copy-Item src\job_apply_agent\local_config.example.py src\job_apply_agent\local_config.py
```

Then edit `src/job_apply_agent/local_config.py`:

```python
OPENAI_API_KEY = "your key"
BROWSER_MODEL = "gpt-4.1-mini"
BROWSER_FALLBACK_MODEL = "gpt-4.1-mini"
```

`local_config.py` is ignored by git.

## Files

- `src/job_apply_agent/`: application source code.
- `tests/`: unit tests for detection, submit guard, and ledger behavior.
- `profiles/user_profile.example.yaml`: personal facts used for applications.
- `profiles/answers.example.yaml`: common application answers.
- `docs/technical_plan.md`: implementation plan.
- `docs/multi_agent_review.md`: design review consensus.
- `tools/simple_review.py`: minimal multi-agent design-review utility.
- `outputs/`: generated review reports.
- `data/`: SQLite ledger and browser-use runtime state.

## Current MVP Behavior

`apply-url` currently:

1. Loads profile and answer-bank YAML.
2. Detects the ATS from the URL.
3. Builds a strict browser-use task that forbids final submission.
4. Runs browser-use unless `--dry-run` is provided.
5. Writes a markdown review report.
6. Records the attempt in `data/applications.sqlite`.

For development checks:

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```

Run the design-review helper:

```powershell
python tools/simple_review.py --offline
```
