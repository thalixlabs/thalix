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

### Code comments
- Each module starts with a docstring stating its role in the architecture, in the terms used in docs/ARCHITECTURE.md (for example: "Fetches the changeset of a pull request. Deterministic, no LLM.").
- Public functions and classes have a docstring that explains why they behave as they do, which assumptions matter, and what callers must know. Do not restate what the code obviously does.
- Comments explain why, not what. Record non-obvious decisions and known limitations in the code, next to the code they concern.
- Comments for a feature are written in the same PR as the feature, not in a later cleanup PR.