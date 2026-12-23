#!/usr/bin/env python3
"""Validate the public AI Team Kit repository without third-party packages."""

from __future__ import annotations

import re
import sys
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skill" / "ai-team-kit"

REQUIRED_ROOT_FILES = (
    "README.md",
    "LICENSE",
    "VERSION",
)

REQUIRED_SKILL_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "assets/AGENTS.en.template.md",
    "assets/AGENTS.zh.template.md",
    "assets/AGENT_WORKFLOW_RULES.en.template.md",
    "assets/AGENT_WORKFLOW_RULES.zh.template.md",
    "assets/CLAUDE.en.template.md",
    "assets/CLAUDE.zh.template.md",
    "assets/HANDOFF.en.template.md",
    "assets/HANDOFF.zh.template.md",
    "references/workflow.md",
    "scripts/review_skill.py",
)

BANNED_SKILL_NAMES = {
    "CHANGELOG.md",
    "HANDOFF.md",
    "INSTALLATION_GUIDE.md",
    "QUICK_REFERENCE.md",
    "README.md",
}

SENSITIVE_PATTERNS = {
    "local absolute path": re.compile(
        r"(?:[A-Za-z]:[\\/]Users[\\/]|(?<![a-z])D:[\\/]|/(?:home|Users)/[^/\s]+/)",
        re.IGNORECASE,
    ),
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "GitHub token": re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    "OpenAI-style key": re.compile(r"sk-[A-Za-z0-9]{20,}"),
    "assigned secret": re.compile(
        r"(?:api[_-]?key|password|secret|token)\s*[:=]\s*['\"][^'\"]+",
        re.IGNORECASE,
    ),
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.DOTALL)
    if not match:
        return {}

    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip("'\"")
    return values


def main() -> int:
    errors: list[str] = []

    for relative in REQUIRED_ROOT_FILES:
        if not (REPO / relative).is_file():
            errors.append(f"Missing repository file: {relative}")

    version_file = REPO / "VERSION"
    if version_file.is_file():
        version = read_text(version_file).strip()
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            errors.append(f"VERSION is not semantic versioning: {version!r}")

    license_file = REPO / "LICENSE"
    if license_file.is_file():
        license_text = read_text(license_file)
        if "MIT License" not in license_text:
            errors.append("LICENSE does not contain the MIT License heading")
        if "Copyright (c) 2026 Judy Z" not in license_text:
            errors.append("LICENSE does not contain the approved Judy Z attribution")

    for relative in REQUIRED_SKILL_FILES:
        if not (SKILL / relative).is_file():
            errors.append(f"Missing skill file: {relative}")

    if SKILL.is_dir():
        for path in SKILL.rglob("*"):
            if path.is_file() and path.name in BANNED_SKILL_NAMES:
                errors.append(f"Auxiliary file must stay outside the skill: {path.relative_to(REPO)}")

    skill_md = SKILL / "SKILL.md"
    if skill_md.is_file():
        frontmatter = parse_frontmatter(read_text(skill_md))
        if set(frontmatter) != {"name", "description"}:
            errors.append("SKILL.md frontmatter must contain only name and description")
        if frontmatter.get("name") != "ai-team-kit":
            errors.append("SKILL.md name must be ai-team-kit")
        if not frontmatter.get("description"):
            errors.append("SKILL.md description must not be empty")

    openai_yaml = SKILL / "agents" / "openai.yaml"
    if openai_yaml.is_file():
        metadata = read_text(openai_yaml)
        for field in ("display_name:", "short_description:", "default_prompt:"):
            if field not in metadata:
                errors.append(f"agents/openai.yaml is missing {field[:-1]}")

    scan_files = [REPO / "README.md"]
    if SKILL.is_dir():
        scan_files.extend(
            path
            for path in SKILL.rglob("*")
            if path.is_file() and path.suffix.lower() in {".md", ".yaml", ".yml", ".py"}
        )
    for path in scan_files:
        if not path.is_file():
            continue
        text = read_text(path)
        for label, pattern in SENSITIVE_PATTERNS.items():
            if pattern.search(text):
                errors.append(f"Sensitive pattern ({label}) in {path.relative_to(REPO)}")

    if errors:
        print("Release validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("AI Team Kit release validation passed.")
    print(f"Version: {read_text(version_file).strip()}")
    print(f"Installable skill files: {len(REQUIRED_SKILL_FILES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
