"""Generate a weekly developer activity report in WEEKLY_REPORT.md using real APIs."""

from __future__ import annotations

import os
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from readme_utils import fetch_json, github_headers
from update_wakatime import fetch_wakatime_stats

DEFAULT_USERNAME = "SRUJAN17-MK"
REPORT_PATH = Path("WEEKLY_REPORT.md")


def _parse_iso(ts: str) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def build_weekly_report(now: datetime, username: str) -> str:
    """Build WEEKLY_REPORT.md from real GitHub API and WakaTime API data."""
    headers = github_headers()
    cutoff = now - timedelta(days=7)

    user = fetch_json(f"https://api.github.com/users/{username}", headers=headers)
    events = fetch_json(
        f"https://api.github.com/users/{username}/events/public?per_page=100",
        headers=headers,
    )

    weekly_events = []
    for ev in events:
        created = _parse_iso(ev.get("created_at", ""))
        if created and created >= cutoff:
            weekly_events.append(ev)

    type_counts = Counter(ev.get("type", "Other") for ev in weekly_events)
    repo_counts = Counter(
        ev.get("repo", {}).get("name", "")
        for ev in weekly_events
        if ev.get("repo", {}).get("name")
    )

    push_commits = sum(
        (ev.get("payload", {}).get("size") or len(ev.get("payload", {}).get("commits", [])))
        for ev in weekly_events
        if ev.get("type") == "PushEvent"
    )

    api_key = os.environ.get("WAKATIME_API_KEY", "").strip()
    waka_payload = fetch_wakatime_stats(api_key) if api_key else None

    if waka_payload:
        waka_data = waka_payload.get("data", {})
        waka_total = (
            waka_data.get("human_readable_total_including_other_language")
            or waka_data.get("human_readable_total")
            or "0 mins"
        )
        langs = waka_data.get("languages") or []
        lang_lines = [
            f"- **{lang.get('name', 'Other')}**: {lang.get('text', '0 mins')} ({float(lang.get('percent', 0.0)):.1f}%)"
            for lang in langs[:5]
        ]
        waka_section = f"**Total Coding Time (Last 7 Days):** `{waka_total}`\n\n" + (
            "\n".join(lang_lines) if lang_lines else "_No language breakdown recorded._"
        )
    else:
        waka_section = "_WakaTime statistics unavailable for this run._"

    active_repos_md = (
        "\n".join(
            f"- [{repo}](https://github.com/{repo}) — {count} event(s)"
            for repo, count in repo_counts.most_common(5)
        )
        if repo_counts
        else "_No public repository events recorded in the last 7 days._"
    )

    return f"""# 📊 Weekly Developer Activity Report

> Window: `{cutoff:%Y-%m-%d}` to `{now:%Y-%m-%d}` (UTC) · User: **[{username}](https://github.com/{username})** · [Back to Profile](README.md)

---

## 🐙 GitHub Activity (Last 7 Days)

| Metric | Count |
| :--- | :--- |
| 📦 **Public Repositories** | {user.get("public_repos", 0)} |
| 👥 **Followers** | {user.get("followers", 0)} |
| ⚡ **Public Events (7d)** | {len(weekly_events)} |
| 🚀 **Push Events / Commits (7d)** | {type_counts.get("PushEvent", 0)} / {push_commits} |
| 🔀 **Pull Request Events (7d)** | {type_counts.get("PullRequestEvent", 0)} |
| 🐛 **Issue Events (7d)** | {type_counts.get("IssuesEvent", 0)} |
| ⭐ **Stars / Forks Given (7d)** | {type_counts.get("WatchEvent", 0)} / {type_counts.get("ForkEvent", 0)} |

### Most Active Repositories (Last 7 Days)

{active_repos_md}

---

## ⏱️ WakaTime Coding Summary

{waka_section}

---

*Generated automatically from GitHub & WakaTime APIs by [generate_weekly_report.py](scripts/generate_weekly_report.py).*
"""


def main() -> None:
    username = os.environ.get("GITHUB_USERNAME", DEFAULT_USERNAME).strip() or DEFAULT_USERNAME
    now = datetime.now(timezone.utc)
    content = build_weekly_report(now, username)

    existing = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
    if content == existing:
        print("WEEKLY_REPORT.md is already up to date.")
        return

    REPORT_PATH.write_text(content, encoding="utf-8")
    print(f"WEEKLY_REPORT.md updated for {now:%Y-%m-%d}.")


if __name__ == "__main__":
    main()
