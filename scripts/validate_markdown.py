"""Validate README.md, generated Markdown files, and GitHub Actions workflows."""

from __future__ import annotations

import re
from pathlib import Path

REQUIRED_README_MARKERS = [
    ("<!-- GITHUB_STATS_START -->", "<!-- GITHUB_STATS_END -->"),
    ("<!-- RECENT_ACTIVITY_START -->", "<!-- RECENT_ACTIVITY_END -->"),
    ("<!-- WAKATIME_START -->", "<!-- WAKATIME_END -->"),
    ("<!-- DEV_QUOTE_START -->", "<!-- DEV_QUOTE_END -->"),
]


def validate_markdown_file(path: Path) -> list[str]:
    """Validate basic structural integrity of a Markdown file."""
    errors: list[str] = []
    if not path.exists():
        return [f"Missing file: {path}"]

    text = path.read_text(encoding="utf-8")
    if not text.strip():
        errors.append(f"{path}: file is empty")

    fence_count = len(re.findall(r"^```", text, flags=re.MULTILINE))
    if fence_count % 2 != 0:
        errors.append(f"{path}: unbalanced code fence count ({fence_count})")

    if re.search(r"\[[^\]]+\]\(\s*\)", text):
        errors.append(f"{path}: contains empty Markdown link target ']()'")

    open_comments = text.count("<!--")
    close_comments = text.count("-->")
    if open_comments != close_comments:
        errors.append(
            f"{path}: unbalanced HTML comments ({open_comments} '<!--' vs {close_comments} '-->')"
        )

    return errors


def validate_readme(path: Path = Path("README.md")) -> list[str]:
    """Validate README.md structure and required automation markers."""
    errors = validate_markdown_file(path)
    if not path.exists():
        return errors

    text = path.read_text(encoding="utf-8")
    for start, end in REQUIRED_README_MARKERS:
        if start not in text or end not in text:
            errors.append(f"{path}: missing marker pair {start} / {end}")
        elif text.index(start) > text.index(end):
            errors.append(f"{path}: marker {start} appears after {end}")

    return errors


def validate_workflows(workflows_dir: Path = Path(".github/workflows")) -> list[str]:
    """Validate workflow files and verify referenced scripts exist."""
    errors: list[str] = []
    if not workflows_dir.exists():
        return [f"Missing directory: {workflows_dir}"]

    yml_files = sorted(workflows_dir.glob("*.yml")) + sorted(workflows_dir.glob("*.yaml"))
    if not yml_files:
        return [f"No workflow files found in {workflows_dir}"]

    for wf in yml_files:
        content = wf.read_text(encoding="utf-8")
        for key in ("name:", "on:", "jobs:"):
            if key not in content:
                errors.append(f"{wf}: missing top-level key '{key}'")

        for script_ref in re.findall(r"python\s+(scripts/[A-Za-z0-9_.-]+\.py)", content):
            if not Path(script_ref).exists():
                errors.append(f"{wf}: referenced script '{script_ref}' does not exist")

    return errors


def main() -> None:
    all_errors: list[str] = []
    all_errors.extend(validate_readme(Path("README.md")))

    for optional_md in (Path("DAILY.md"), Path("WEEKLY_REPORT.md")):
        if optional_md.exists():
            all_errors.extend(validate_markdown_file(optional_md))

    for doc in sorted(Path("docs").glob("*.md")) if Path("docs").exists() else []:
        all_errors.extend(validate_markdown_file(doc))

    all_errors.extend(validate_workflows())

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}")
        raise SystemExit(1)

    print("All Markdown files and GitHub Actions workflows passed validation.")


if __name__ == "__main__":
    main()
