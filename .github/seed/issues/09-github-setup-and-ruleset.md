---
title: "GitHub setup: labels, milestones, issues, Projects v2, branch ruleset"
type: Story
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Seed GitHub labels, milestones, and issues from `.github/seed/`, configure the Projects v2 roadmap, and enable the `main` branch ruleset once CI is green.

## Acceptance criteria
- [ ] Labels, milestones, and issues are seeded from `.github/seed/`
- [ ] Projects v2 "thalix roadmap" is created with Status, Priority, Size, and Iteration fields
- [ ] `main` branch ruleset (PR required, CI checks required) is created only after the first CI run is green
- [ ] `.github/seed/` is removed in a follow-up PR
