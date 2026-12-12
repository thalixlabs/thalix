---
title: "Personal dotfiles repo installs claude and agy and links config to ~/.persist"
type: Task
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p1]
milestone: "M0 foundation"
---

## Goal
Set up a separate public dotfiles repository whose `install.sh` installs `claude` and `agy` and symlinks their config directories into `~/.persist`.

## Acceptance criteria
- [ ] Separate public dotfiles repository contains `install.sh`
- [ ] `install.sh` installs `claude` and `agy` and symlinks their config directories into `~/.persist`
- [ ] Repository contains no secrets
- [ ] Verified by rebuilding the dev container
