# Contributing to thalix

Thanks for your interest. thalix is pre-alpha, so the rules are light but firm.

- Open an issue before any big change and agree on the approach there.
- Keep pull requests small and focused on one issue; link it with `Closes #<number>`.
- Use Conventional Commits and branch names like `feat/<issue#>-slug`.
- PRs are squash merged.
- CI (`ci` job: ruff, pyright, pytest) must pass before merge.
- Never commit secrets.

## Development
Open the repo in the Dev Container (or a Codespace), then:

```
uv sync
uv run ruff check && uv run ruff format --check
uv run pyright
uv run pytest
```