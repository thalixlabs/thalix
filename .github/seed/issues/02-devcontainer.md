---
title: "Dev Container that works locally and in GitHub Codespaces"
type: Story
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Provide a `.devcontainer/Dockerfile` and `devcontainer.json` with Python 3.12, uv, git, gh, and Node that works both locally and in GitHub Codespaces.

## Acceptance criteria
- [ ] `.devcontainer/Dockerfile` installs Python 3.12, uv, git, gh, and Node with no AI CLI baked in
- [ ] `devcontainer.json` mounts a named volume at `~/.persist` and sets `GH_CONFIG_DIR` to point to it
- [ ] Configuration contains no host-specific paths
- [ ] Container builds and starts cleanly in GitHub Codespaces
