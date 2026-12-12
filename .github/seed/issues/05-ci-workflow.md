---
title: "CI: ruff, pyright, pytest on pull requests"
type: Story
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Add `.github/workflows/ci.yml` to run ruff, pyright, and pytest on pull requests and pushes to `main`.

## Acceptance criteria
- [ ] `.github/workflows/ci.yml` runs `uv run ruff check`, `uv run ruff format --check`, `uv run pyright`, and `uv run pytest`
- [ ] Triggers on pull requests and pushes to `main`
- [ ] Job names are stable so they can be configured as required status checks
