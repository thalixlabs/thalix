---
title: "Python project skeleton with Typer CLI"
type: Story
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Set up the initial Python 3.12 package structure under `src/thalix/` with `pyproject.toml`, Typer CLI entrypoint, and tooling configuration.

## Acceptance criteria
- [ ] `pyproject.toml` configures uv, ruff, pyright, and pytest
- [ ] `src/thalix/` provides a working Typer CLI app
- [ ] At least one smoke test exists and passes via `uv run pytest`
- [ ] `uv run ruff check`, `uv run ruff format --check`, and `uv run pyright` pass
