from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml
from pypdf import PdfReader


EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"(?:\+?1[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}")
URL_RE = re.compile(r"(?<!@)(?:https?://)?(?:www\.)?(?:linkedin\.com/in/|github\.com/)[^\s,;)]*")


def extract_resume_text(resume_path: str) -> str:
    path = Path(resume_path).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Resume file not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Only PDF resumes are supported for extraction right now: {path}")

    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages).strip()


def profile_from_resume_text(text: str) -> dict[str, Any]:
    cleaned_lines = [line.strip() for line in text.splitlines() if line.strip()]
    email = _first_match(EMAIL_RE, text)
    phone = _first_match(PHONE_RE, text)
    urls = _unique(URL_RE.findall(text))

    linkedin = _first_contains(urls, "linkedin.com/in/")
    github = _shorten_github(_first_contains(urls, "github.com/"))
    portfolio = next(
        (url for url in urls if url not in {linkedin, github} and "github.com/" not in url.lower()),
        "",
    )

    full_name = _guess_name(cleaned_lines, email=email, phone=phone)
    first_name, last_name = _split_name(full_name)

    return {
        "identity": {
            "first_name": first_name,
            "last_name": last_name,
            "full_name": full_name,
            "email": email or "",
            "phone": phone or "",
            "location": _guess_location(cleaned_lines),
        },
        "links": {
            "linkedin": _normalize_url(linkedin),
            "github": _normalize_url(github),
            "portfolio": _normalize_url(portfolio),
        },
        "work_authorization": {
            "authorized_us": None,
            "requires_sponsorship": None,
        },
        "resume": {
            "skills": _guess_skills(text),
            "extracted_text_excerpt": text[:3000],
        },
        "preferences": {},
        "eeoc": {
            "auto_answer": False,
        },
    }


def write_profile_from_resume(resume_path: str, output_dir: str = "data/generated_profiles") -> Path:
    text = extract_resume_text(resume_path)
    profile = profile_from_resume_text(text)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{Path(resume_path).stem}.profile.yaml"
    out_path.write_text(yaml.safe_dump(profile, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return out_path


def _first_match(pattern: re.Pattern[str], text: str) -> str:
    match = pattern.search(text)
    return match.group(0).strip() if match else ""


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    unique_values: list[str] = []
    for value in values:
        clean = value.strip().rstrip(".")
        if clean and clean not in seen:
            seen.add(clean)
            unique_values.append(clean)
    return unique_values


def _first_contains(values: list[str], needle: str) -> str:
    return next((value for value in values if needle in value.lower()), "")


def _guess_name(lines: list[str], *, email: str, phone: str) -> str:
    if email:
        for index, line in enumerate(lines):
            if email.lower() in line.lower():
                candidates = []
                if index > 0:
                    candidates.append(lines[index - 1])
                candidates.append(line)
                for candidate_line in candidates:
                    candidate = _name_from_line(candidate_line, email=email, phone=phone)
                    if candidate:
                        return candidate

    for line in lines[:8]:
        candidate = _name_from_line(line, email=email, phone=phone)
        if candidate:
            return candidate
    return ""


def _name_from_line(line: str, *, email: str, phone: str) -> str:
    lowered = line.lower()
    if email:
        line = re.sub(re.escape(email), " ", line, flags=re.IGNORECASE)
    if phone:
        line = line.replace(phone, " ")
    if "linkedin" in lowered or "github" in lowered or "http" in lowered or "@" in lowered:
        return ""
    line = re.sub(r"\b(male|female|email|phone|position|engineer|developer)\b", " ", line, flags=re.IGNORECASE)
    words = re.findall(r"[A-Za-z][A-Za-z.'-]*", line)
    if 2 <= len(words) <= 4 and len(" ".join(words)) <= 60:
        return " ".join(words)
    return ""


def _split_name(full_name: str) -> tuple[str, str]:
    parts = full_name.split()
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], ""
    return parts[0], " ".join(parts[1:])


def _guess_location(lines: list[str]) -> str:
    for line in lines[:12]:
        if re.search(r"\b[A-Z][a-zA-Z .'-]+,\s*[A-Z]{2}\b", line):
            return line
    return ""


def _normalize_url(url: str) -> str:
    if not url:
        return ""
    if url.startswith(("http://", "https://")):
        return url
    return f"https://{url}"


def _shorten_github(url: str) -> str:
    if not url:
        return ""
    match = re.search(r"github\.com/([^/\s]+)", url, flags=re.IGNORECASE)
    if not match:
        return url
    return f"github.com/{match.group(1)}"


def _guess_skills(text: str) -> list[str]:
    common_skills = [
        "Python",
        "JavaScript",
        "TypeScript",
        "React",
        "Node.js",
        "SQL",
        "Machine Learning",
        "LLM",
        "NLP",
        "PyTorch",
        "TensorFlow",
        "AWS",
        "Docker",
        "Kubernetes",
    ]
    lowered = text.lower()
    return [skill for skill in common_skills if skill.lower() in lowered]
