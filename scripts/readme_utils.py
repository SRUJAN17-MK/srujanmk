"""Shared utilities for automated GitHub profile README updates."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_README_PATH = Path("README.md")


def github_headers(token: str | None = None) -> dict[str, str]:
    """Return HTTP headers for GitHub REST API requests."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "srujanmk-profile-automation",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    resolved_token = (token or os.environ.get("GITHUB_TOKEN", "")).strip()
    if resolved_token:
        headers["Authorization"] = f"Bearer {resolved_token}"
    return headers


def fetch_json(
    url: str,
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> Any:
    """Fetch and parse a JSON payload from an HTTPS URL."""
    req_headers = {"User-Agent": "srujanmk-profile-automation"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def replace_section(
    start_marker: str,
    end_marker: str,
    new_body: str,
    readme_path: Path = DEFAULT_README_PATH,
) -> bool:
    """Replace content between HTML comment markers in README.md.

    Returns True if the file content changed, False otherwise.
    """
    content = readme_path.read_text(encoding="utf-8")
    if start_marker not in content or end_marker not in content:
        raise ValueError(
            f"Missing required markers {start_marker!r} / {end_marker!r} in {readme_path}"
        )

    before, remaining = content.split(start_marker, 1)
    _, after = remaining.split(end_marker, 1)

    updated = f"{before}{start_marker}\n{new_body.strip()}\n{end_marker}{after}"
    if updated == content:
        return False

    readme_path.write_text(updated, encoding="utf-8")
    return True
