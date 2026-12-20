"""Update the recent public GitHub activity section in README.md."""

from __future__ import annotations

import os
from datetime import datetime

from readme_utils import fetch_json, github_headers, replace_section

START_MARKER = "<!-- RECENT_ACTIVITY_START -->"
END_MARKER = "<!-- RECENT_ACTIVITY_END -->"
DEFAULT_USERNAME = "SRUJAN17-MK"
MAX_EVENTS = 7


def _repo_link(repo_name: str) -> str:
    return f"[{repo_name}](https://github.com/{repo_name})"


def _format_date(iso_ts: str) -> str:
    if not iso_ts:
        return ""
    try:
        dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return iso_ts[:10]


def format_event(event: dict) -> str | None:
    """Convert a GitHub public event object into a concise Markdown bullet."""
    event_type = event.get("type", "")
    repo = event.get("repo", {}).get("name", "")
    if not repo:
        return None

    payload = event.get("payload", {})
    date_str = _format_date(event.get("created_at", ""))
    date_suffix = f" `({date_str})`" if date_str else ""
    repo_md = _repo_link(repo)

    if event_type == "PushEvent":
        commits = payload.get("size") or len(payload.get("commits", []))
        branch = (payload.get("ref") or "").replace("refs/heads/", "")
        branch_info = f" on `{branch}`" if branch else ""
        if commits:
            noun = "commit" if commits == 1 else "commits"
            return f"- 🚀 Pushed {commits} {noun} to {repo_md}{branch_info}{date_suffix}"
        return f"- 🚀 Pushed updates to {repo_md}{branch_info}{date_suffix}"

    if event_type == "PullRequestEvent":
        action = payload.get("action", "updated")
        pr = payload.get("pull_request", {})
        number = pr.get("number") or payload.get("number")
        pr_url = pr.get("html_url", f"https://github.com/{repo}/pulls")
        label = f"[#{number}]({pr_url})" if number else "a pull request"
        return f"- 🔀 {action.capitalize()} pull request {label} in {repo_md}{date_suffix}"

    if event_type == "IssuesEvent":
        action = payload.get("action", "updated")
        issue = payload.get("issue", {})
        number = issue.get("number")
        issue_url = issue.get("html_url", f"https://github.com/{repo}/issues")
        label = f"[#{number}]({issue_url})" if number else "an issue"
        return f"- 🐛 {action.capitalize()} issue {label} in {repo_md}{date_suffix}"

    if event_type == "IssueCommentEvent":
        issue = payload.get("issue", {})
        number = issue.get("number")
        comment_url = payload.get("comment", {}).get("html_url") or issue.get("html_url", "")
        label = f"[#{number}]({comment_url})" if number and comment_url else "an issue/PR"
        return f"- 💬 Commented on {label} in {repo_md}{date_suffix}"

    if event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "repository")
        ref = payload.get("ref")
        target = f"`{ref}` in {repo_md}" if ref else repo_md
        return f"- ✨ Created {ref_type} {target}{date_suffix}"

    if event_type == "ReleaseEvent":
        tag = payload.get("release", {}).get("tag_name", "")
        tag_info = f" `{tag}`" if tag else ""
        return f"- 🏷️ Published release{tag_info} in {repo_md}{date_suffix}"

    if event_type == "ForkEvent":
        return f"- 🍴 Forked {repo_md}{date_suffix}"

    if event_type == "WatchEvent":
        return f"- ⭐ Starred {repo_md}{date_suffix}"

    return None


def main() -> None:
    username = os.environ.get("GITHUB_USERNAME", DEFAULT_USERNAME).strip() or DEFAULT_USERNAME
    headers = github_headers()

    events = fetch_json(
        f"https://api.github.com/users/{username}/events/public?per_page=30",
        headers=headers,
    )

    items: list[str] = []
    for event in events:
        formatted = format_event(event)
        if formatted:
            items.append(formatted)
        if len(items) >= MAX_EVENTS:
            break

    body = "\n".join(items) if items else "_No recent public GitHub activity found._"
    changed = replace_section(START_MARKER, END_MARKER, body)
    status = "updated" if changed else "already up to date"
    print(f"Recent GitHub activity {status} ({len(items)} items).")


if __name__ == "__main__":
    main()
