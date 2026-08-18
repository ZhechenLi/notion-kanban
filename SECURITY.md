# Security

## Supported version

The latest release on the default branch receives security fixes during Alpha.

## Reporting a vulnerability

Do not open a public issue containing a Notion token, private board URL, browser
credential, or personal project path. Use GitHub's private vulnerability
reporting for this repository when available.

Include the affected version, reproduction steps, impact, and a minimal example
with all private values removed. You should receive an initial response within
seven days.

## Data boundary

This repository must never include user registry files. Local mappings belong
under `${CODEX_HOME:-$HOME/.codex}/notion-kanban/boards.json` and are ignored by
the repository. The skill does not need or store Notion API tokens.
