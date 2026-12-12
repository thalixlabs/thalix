# AGENTS.md

Canonical instructions for AI coding agents working on thalix (AI code review CLI, Python 3.12, uv).

## Workflow
- Issue first: every change starts from a GitHub issue. Do not start work without one.
- Keep PRs small and focused on one issue. The PR body must contain `Closes #<issue>`.
- Branch names: `feat/<issue#>-slug` (use `fix/`, `docs/`, `chore/` as appropriate).
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`).

## Before opening a PR
Run all of these and make sure they pass:

```
uv run ruff check
uv run ruff format --check
uv run pyright
uv run pytest
```

## Rules
- Never commit secrets (API keys, tokens, `.env`, credentials). Use environment variables.
- Keep external calls (subprocess, HTTP) injectable so they can be tested with mocks.
- Anything not configured is reported as "not configured", not as an error.