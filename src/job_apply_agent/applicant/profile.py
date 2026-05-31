from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class ApplicantBundle:
    profile: dict[str, Any]
    answers: dict[str, Any]
    resume_path: str | None = None

    def safe_summary(self) -> str:
        lines: list[str] = []
        lines.append("Profile:")
        lines.extend(_render_mapping(self.profile, redact_keys={"api_key", "password", "token", "secret"}))
        lines.append("Answer bank:")
        lines.extend(_render_mapping(self.answers, redact_keys={"api_key", "password", "token", "secret"}))
        return "\n".join(lines)


def load_applicant_bundle(profile_path: str, answers_path: str, resume_path: str | None) -> ApplicantBundle:
    profile = _read_yaml(Path(profile_path))
    answers = _read_yaml(Path(answers_path))
    if resume_path:
        resolved_resume = str(Path(resume_path).expanduser().resolve())
        if not Path(resolved_resume).exists():
            raise FileNotFoundError(f"Resume file not found: {resolved_resume}")
    else:
        resolved_resume = None
    return ApplicantBundle(profile=profile, answers=answers, resume_path=resolved_resume)


def apply_profile_overrides(profile: dict[str, Any], *, phone: str | None = None) -> dict[str, Any]:
    if phone:
        identity = profile.setdefault("identity", {})
        if not isinstance(identity, dict):
            identity = {}
            profile["identity"] = identity
        identity["phone"] = phone
    return profile


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"YAML file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected mapping in YAML file: {path}")
    return data


def _render_mapping(data: dict[str, Any], redact_keys: set[str], prefix: str = "") -> list[str]:
    lines: list[str] = []
    for key, value in data.items():
        full_key = f"{prefix}.{key}" if prefix else str(key)
        if isinstance(value, dict):
            lines.append(f"- {full_key}:")
            lines.extend(_render_mapping(value, redact_keys, full_key))
        else:
            rendered = "[REDACTED]" if any(part in str(key).lower() for part in redact_keys) else value
            lines.append(f"- {full_key}: {rendered}")
    return lines
