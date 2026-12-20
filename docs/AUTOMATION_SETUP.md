# GitHub Profile Automation Setup Guide

This repository uses GitHub Actions to keep profile sections in `README.md` and contribution snake SVGs up to date automatically.

## Workflows Overview

| Workflow | File | Schedule (UTC) | Purpose |
| :--- | :--- | :--- | :--- |
| **Contribution Snake** | `.github/workflows/snake.yml` | Daily at `00:00` | Generates light & dark contribution snake SVGs via `Platane/snk` and publishes them to the `output` branch. |
| **Daily Developer Quote** | `.github/workflows/daily-quote.yml` | Daily at `00:17` | Fetches a daily quote (with fallback) and updates `<!-- DEV_QUOTE_START -->` ... `<!-- DEV_QUOTE_END -->`. |
| **Profile Statistics** | `.github/workflows/profile-stats.yml` | Daily at `01:15` | Fetches real public repo, star, fork, follower, and language stats from the GitHub REST API. |
| **Recent Activity** | `.github/workflows/activity-update.yml` | Daily at `02:30` | Fetches recent public pushes, PRs, issues, and repo events from the GitHub REST API. |
| **WakaTime Coding Activity** | `.github/workflows/wakatime.yml` | Daily at `03:45` | Updates coding time and language breakdown when `WAKATIME_API_KEY` is configured; skips gracefully otherwise. |

All workflows support manual execution via **Actions → Select workflow → Run workflow** (`workflow_dispatch`).

## Required Repository Permissions

1. Open **Settings → Actions → General** in `SRUJAN17-MK/srujanmk`.
2. Under **Workflow permissions**, ensure **Read and write permissions** is enabled (each workflow also requests `contents: write` at least-privilege scope).

## Repository Secrets

| Secret Name | Required? | Description |
| :--- | :--- | :--- |
| `GITHUB_TOKEN` | Automatic | Provided automatically by GitHub Actions. Used for GitHub API requests, committing `README.md` updates, and pushing snake SVGs to the `output` branch. |
| `WAKATIME_API_KEY` | Optional | Your personal WakaTime API key (from WakaTime Account Settings). If omitted, `wakatime.yml` skips the update gracefully without failing. |

## Contribution Snake (`output` branch)

- `snake.yml` generates:
  - `github-contribution-grid-snake.svg` (light theme)
  - `github-contribution-grid-snake-dark.svg` (dark theme)
- Assets are deployed to the `output` branch using `crazy-max/ghaction-github-pages` with `github-actions[bot]` attribution.
- `README.md` uses `<picture>` with `prefers-color-scheme` media queries so GitHub automatically displays the matching theme.

## Security & Integrity Notes

- Third-party actions are pinned to verified commit SHAs.
- Automated commits use `github-actions[bot]` (`41898282+github-actions[bot]@users.noreply.github.com`) and are skipped when there are no file changes (`git diff --cached --quiet`).
- Workflows trigger only on `schedule` and `workflow_dispatch`, preventing infinite commit loops.
- `WAKATIME_API_KEY` is never logged or written to `README.md`.
