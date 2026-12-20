"""Update the GitHub profile statistics section in README.md."""

from __future__ import annotations

import os
from collections import Counter

from readme_utils import fetch_json, github_headers, replace_section

START_MARKER = "<!-- GITHUB_STATS_START -->"
END_MARKER = "<!-- GITHUB_STATS_END -->"
DEFAULT_USERNAME = "SRUJAN17-MK"


def fetch_all_public_repos(username: str, headers: dict[str, str]) -> list[dict]:
    """Fetch all public repositories owned by the user via GitHub REST API."""
    repos: list[dict] = []
    for page in range(1, 6):
        url = (
            f"https://api.github.com/users/{username}/repos"
            f"?type=owner&per_page=100&page={page}"
        )
        batch = fetch_json(url, headers=headers)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
    return repos


def format_stats_markdown(user: dict, repos: list[dict]) -> str:
    """Build a Markdown summary table from real GitHub API statistics."""
    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)
    following = user.get("following", 0)
    total_stars = sum(repo.get("stargazers_count", 0) for repo in repos)
    total_forks = sum(repo.get("forks_count", 0) for repo in repos)

    lang_counts = Counter(
        repo["language"] for repo in repos if repo.get("language")
    )
    top_langs = ", ".join(
        f"{lang} ({count})" for lang, count in lang_counts.most_common(5)
    ) or "N/A"

    lines = [
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| 📦 **Public Repositories** | {public_repos} |",
        f"| ⭐ **Total Stars** | {total_stars} |",
        f"| 🍴 **Total Forks** | {total_forks} |",
        f"| 👥 **Followers / Following** | {followers} / {following} |",
        f"| 💻 **Top Languages (by repos)** | {top_langs} |",
    ]
    return "\n".join(lines)


def main() -> None:
    username = os.environ.get("GITHUB_USERNAME", DEFAULT_USERNAME).strip() or DEFAULT_USERNAME
    headers = github_headers()

    user = fetch_json(f"https://api.github.com/users/{username}", headers=headers)
    repos = fetch_all_public_repos(username, headers=headers)
    markdown = format_stats_markdown(user, repos)

    changed = replace_section(START_MARKER, END_MARKER, markdown)
    status = "updated" if changed else "already up to date"
    print(f"GitHub profile statistics {status} for {username}.")


if __name__ == "__main__":
    main()
