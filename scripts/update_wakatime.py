"""Update the WakaTime coding activity section in README.md when configured."""

from __future__ import annotations

import base64
import os
import urllib.error

from readme_utils import fetch_json, replace_section

START_MARKER = "<!-- WAKATIME_START -->"
END_MARKER = "<!-- WAKATIME_END -->"
WAKATIME_STATS_URL = "https://wakatime.com/api/v1/users/current/stats/last_7_days"


def _progress_bar(percent: float, width: int = 20) -> str:
    filled = round((max(0.0, min(100.0, percent)) / 100.0) * width)
    return "█" * filled + "░" * (width - filled)


def format_wakatime_markdown(payload: dict) -> str:
    """Format WakaTime last-7-days stats into a clean Markdown block."""
    data = payload.get("data", {})
    total_text = (
        data.get("human_readable_total_including_other_language")
        or data.get("human_readable_total")
        or "0 mins"
    )
    languages = data.get("languages") or []

    lines = [f"**Last 7 Days Coding Time:** `{total_text}`", ""]
    if not languages:
        lines.append("_No language breakdown recorded yet for the past 7 days._")
        return "\n".join(lines)

    lines.append("```text")
    for lang in languages[:6]:
        name = str(lang.get("name", "Other"))[:14].ljust(14)
        text = str(lang.get("text", "0 mins"))[:14].ljust(14)
        pct = float(lang.get("percent", 0.0))
        bar = _progress_bar(pct)
        lines.append(f"{name} {text} {bar} {pct:5.1f}%")
    lines.append("```")
    return "\n".join(lines)


def fetch_wakatime_stats(api_key: str) -> dict | None:
    """Fetch last-7-days WakaTime stats using Bearer (OAuth) or Basic (API key) auth."""
    cleaned_key = api_key.strip()
    if not cleaned_key:
        return None

    if cleaned_key.startswith("waka_") and not cleaned_key.startswith("waka_tok_"):
        token = base64.b64encode(f"{cleaned_key}:".encode("utf-8")).decode("ascii")
        headers = {"Authorization": f"Basic {token}"}
    else:
        headers = {"Authorization": f"Bearer {cleaned_key}"}

    try:
        return fetch_json(WAKATIME_STATS_URL, headers=headers, timeout=20)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"WakaTime API returned HTTP {exc.code}: {body}; skipping update gracefully.")
        return None
    except Exception as exc:
        print(f"Failed to fetch WakaTime stats ({type(exc).__name__}); skipping gracefully.")
        return None


def main() -> None:
    api_key = os.environ.get("WAKATIME_API_KEY", "").strip()
    if not api_key:
        print("WAKATIME_API_KEY is not configured; skipping WakaTime update gracefully.")
        return

    payload = fetch_wakatime_stats(api_key)
    if payload is None:
        return

    markdown = format_wakatime_markdown(payload)
    changed = replace_section(START_MARKER, END_MARKER, markdown)
    status = "updated" if changed else "already up to date"
    print(f"WakaTime coding activity {status}.")


if __name__ == "__main__":
    main()
