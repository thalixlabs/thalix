---
title: "Document how claude and agy logins persist in the dev container"
type: Task
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Document the procedure for logging into `claude` and `agy` inside the dev container and persisting credentials via `~/.persist`.

## Acceptance criteria
- [ ] Documents login steps inside the container and persistence via `~/.persist`
- [ ] Explains what happens after volume deletion
- [ ] States that credentials are never copied into the repo or to other tools
- [ ] Includes a verification check confirming login survives a container rebuild
