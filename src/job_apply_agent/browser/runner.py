from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BrowserUseRunResult:
    success: bool | None
    final_text: str
    screenshot_paths: list[str]


async def run_browser_use_task(
    task: str,
    *,
    model: str,
    resume_path: str | None,
    headless: bool,
    max_steps: int,
) -> BrowserUseRunResult:
    _configure_browser_use_workspace()
    try:
        from browser_use import Agent, Browser, ChatOpenAI
    except ImportError as exc:
        raise RuntimeError(
            "browser-use is not installed in this environment. Install project dependencies first."
        ) from exc

    browser = Browser(headless=headless)
    available_file_paths = [str(Path(resume_path).resolve())] if resume_path else []
    agent = Agent(
        task=task,
        llm=ChatOpenAI(model=model),
        fallback_llm=ChatOpenAI(model=os.environ.get("BROWSER_FALLBACK_MODEL", "gpt-4.1-mini")),
        browser=browser,
        available_file_paths=available_file_paths,
        max_actions_per_step=1,
        use_thinking=False,
        flash_mode=True,
        use_judge=False,
    )
    history = await agent.run(max_steps=max_steps)
    final_text = ""
    if hasattr(history, "final_result"):
        maybe_final = history.final_result()
        final_text = maybe_final or ""
    if not final_text:
        final_text = str(history)

    screenshots: list[str] = []
    if hasattr(history, "screenshot_paths"):
        screenshots = [p for p in history.screenshot_paths() if p]

    success = history.is_successful() if hasattr(history, "is_successful") else None
    return BrowserUseRunResult(success=success, final_text=final_text, screenshot_paths=screenshots)


def run_browser_use_task_sync(
    task: str,
    *,
    model: str,
    resume_path: str | None,
    headless: bool,
    max_steps: int,
) -> BrowserUseRunResult:
    return asyncio.run(
        run_browser_use_task(
            task,
            model=model,
            resume_path=resume_path,
            headless=headless,
            max_steps=max_steps,
        )
    )


def _configure_browser_use_workspace() -> None:
    config_dir = Path("data/browseruse/config").resolve()
    config_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("BROWSER_USE_CONFIG_DIR", str(config_dir))
