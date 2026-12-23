"""Generate the daily developer dashboard in DAILY.md using real GitHub and WakaTime data."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

from readme_utils import fetch_json, github_headers
from update_quote import get_quote
from update_wakatime import fetch_wakatime_stats

DEFAULT_USERNAME = "SRUJAN17-MK"
DAILY_PATH = Path("DAILY.md")

MOTIVATIONS = [
    "Small, consistent commits compound into remarkable systems.",
    "Read the error message carefully — it is usually telling you the exact truth.",
    "Make it work, make it clean, then make it fast.",
    "Every complex problem is a sequence of small, solvable steps.",
    "Good code communicates intent to the next engineer who reads it.",
    "Tests turn fear of refactoring into confidence.",
    "Focus on fundamentals: data structures, clarity, and reliability.",
    "Debug with hypotheses, not guesses.",
    "Ship steadily, measure honestly, and keep learning.",
    "Simplicity is the hardest and most valuable engineering skill.",
]

CHALLENGES = [
    ("Two Sum (Hash Map)", "Easy", "Arrays & Hashing", "Solve in O(n) time and explain the space-time tradeoff."),
    ("Valid Parentheses", "Easy", "Stack", "Handle all bracket pairs cleanly and test edge cases."),
    ("Sliding Window Maximum", "Hard", "Monotonic Deque", "Maintain a decreasing deque in O(n) time."),
    ("LRU Cache", "Medium", "Design / LinkedHashMap", "Implement get and put in O(1) average time."),
    ("Binary Search on Answer", "Medium", "Binary Search", "Identify the monotonic predicate and boundary conditions."),
    ("Course Schedule", "Medium", "Graphs / Topological Sort", "Detect cycles in a directed graph using Kahn's algorithm."),
    ("Merge Intervals", "Medium", "Sorting & Intervals", "Sort by start time and merge overlapping ranges in one pass."),
    ("Rate Limiter Design", "Medium", "System Design", "Compare token bucket vs. sliding window log trade-offs."),
    ("Kth Largest Element", "Medium", "Heap / Quickselect", "Implement using a min-heap of size k."),
    ("Trie (Prefix Tree)", "Medium", "Trees / Strings", "Support insert, search, and startsWith operations."),
    ("Longest Substring Without Repeating Characters", "Medium", "Sliding Window", "Track last-seen indices in a dictionary."),
    ("SQL Top-N per Group", "Medium", "SQL / Databases", "Write a query using DENSE_RANK() OVER (PARTITION BY ...)."),
]

FUN_FACTS = [
    "In 1947, Grace Hopper's team documented an actual moth trapped in a relay of the Harvard Mark II computer as the 'first actual case of bug being found.'",
    "Ada Lovelace published the first algorithm intended for a machine (Charles Babbage's Analytical Engine) in 1843.",
    "Python is named after the British comedy troupe Monty Python, not the snake.",
    "Git was created by Linus Torvalds in 2005 in just about two weeks to manage Linux kernel development.",
    "The Unix epoch (00:00:00 UTC on 1 January 1970) is the reference point for POSIX time.",
    "HTTP status code 418 ('I'm a teapot') was defined in 1998 as an April Fools' joke in RFC 2324 (Hyper Text Coffee Pot Control Protocol).",
    "The first computer mouse, invented by Douglas Engelbart in the 1960s, had a wooden shell and two metal wheels.",
    "NASA's Apollo 11 Guidance Computer had roughly 36,864 words of read-only rope memory and 2,048 words of RAM.",
    "The term 'debugging' predates electronic computers — Thomas Edison used it in 1878 to describe mechanical faults.",
    "UTF-8 was designed in 1992 by Ken Thompson and Rob Pike on a placemat at a New Jersey diner.",
]


def _pick_daily(items: list, day_index: int):
    return items[day_index % len(items)]


def _fetch_github_snapshot(username: str) -> dict[str, str]:
    """Fetch real GitHub profile & recent public event counts."""
    headers = github_headers()
    try:
        user = fetch_json(f"https://api.github.com/users/{username}", headers=headers)
        events = fetch_json(
            f"https://api.github.com/users/{username}/events/public?per_page=30",
            headers=headers,
        )
        return {
            "public_repos": str(user.get("public_repos", 0)),
            "followers": str(user.get("followers", 0)),
            "recent_events": str(len(events)),
        }
    except Exception as exc:
        print(f"Failed to fetch GitHub snapshot ({type(exc).__name__}); using fallback.")
        return {
            "public_repos": "Unavailable",
            "followers": "Unavailable",
            "recent_events": "Unavailable",
        }


def _fetch_wakatime_total() -> str:
    """Fetch real last-7-days coding time from WakaTime when configured."""
    api_key = os.environ.get("WAKATIME_API_KEY", "").strip()
    if not api_key:
        return "Not configured"
    payload = fetch_wakatime_stats(api_key)
    if not payload:
        return "Unavailable"
    data = payload.get("data", {})
    return str(
        data.get("human_readable_total_including_other_language")
        or data.get("human_readable_total")
        or "0 mins"
    )


def build_daily_markdown(now: datetime, username: str) -> str:
    """Build the DAILY.md Markdown dashboard."""
    day_of_year = now.timetuple().tm_yday
    quote, author = get_quote()
    motivation = _pick_daily(MOTIVATIONS, day_of_year)
    title, difficulty, topic, prompt = _pick_daily(CHALLENGES, day_of_year)
    fun_fact = _pick_daily(FUN_FACTS, day_of_year)

    gh = _fetch_github_snapshot(username)
    waka_total = _fetch_wakatime_total()

    return f"""# 📅 Daily Developer Dashboard — {now:%B %d, %Y}

> Automated daily snapshot for **[{username}](https://github.com/{username})** · [Back to Profile](README.md)

---

## 💡 Quote of the Day

> "{quote}"
>
> — **{author}**

---

## 🔥 Daily Motivation

**{motivation}**

---

## 📊 Live Snapshot

| Metric | Value |
| :--- | :--- |
| 📅 **Date (UTC)** | `{now:%Y-%m-%d}` (Day {day_of_year}) |
| 📦 **Public Repositories** | {gh["public_repos"]} |
| 👥 **Followers** | {gh["followers"]} |
| ⚡ **Recent Public Events (last 30 fetched)** | {gh["recent_events"]} |
| ⏱️ **WakaTime (Last 7 Days)** | `{waka_total}` |

---

## 🎯 Daily Coding Challenge

- **Problem:** {title}
- **Topic:** {topic}
- **Difficulty:** {difficulty}
- **Goal:** {prompt}

- [ ] Read & understand constraints
- [ ] Write a clean solution with edge-case tests
- [ ] Analyze time & space complexity

---

## 🌟 Programming Fun Fact

{fun_fact}

---

*Generated automatically by [generate_daily.py](scripts/generate_daily.py).*
"""


def main() -> None:
    username = os.environ.get("GITHUB_USERNAME", DEFAULT_USERNAME).strip() or DEFAULT_USERNAME
    now = datetime.now(timezone.utc)
    content = build_daily_markdown(now, username)

    existing = DAILY_PATH.read_text(encoding="utf-8") if DAILY_PATH.exists() else ""
    if content == existing:
        print("DAILY.md is already up to date.")
        return

    DAILY_PATH.write_text(content, encoding="utf-8")
    print(f"DAILY.md updated for {now:%Y-%m-%d}.")


if __name__ == "__main__":
    main()
