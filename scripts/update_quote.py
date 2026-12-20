"""Update the daily developer quote section in README.md."""

from __future__ import annotations

from readme_utils import fetch_json, replace_section

START_MARKER = "<!-- DEV_QUOTE_START -->"
END_MARKER = "<!-- DEV_QUOTE_END -->"

FALLBACK_QUOTE = "First, solve the problem. Then, write the code."
FALLBACK_AUTHOR = "John Johnson"


def get_quote() -> tuple[str, str]:
    """Fetch a random quote from DummyJSON, falling back gracefully on error."""
    try:
        data = fetch_json("https://dummyjson.com/quotes/random", timeout=20)
        quote = str(data["quote"]).replace("\n", " ").strip()
        author = str(data["author"]).strip()
        if quote and author:
            return quote, author
    except Exception as exc:
        print(f"Failed to fetch live quote ({type(exc).__name__}: {exc}); using fallback.")

    return FALLBACK_QUOTE, FALLBACK_AUTHOR


def main() -> None:
    quote, author = get_quote()
    new_quote = f'> "{quote}"\n>\n> — **{author}**'
    changed = replace_section(START_MARKER, END_MARKER, new_quote)
    status = "updated" if changed else "unchanged"
    print(f"Daily developer quote {status}: '{quote}' — {author}")


if __name__ == "__main__":
    main()
