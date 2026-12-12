---
title: "L0: PR/branch diff and exclusion rules"
type: Story
parent: "10-epic-m1-minimal-review"
labels: [area:l0, prio:p0]
milestone: "M1 minimal review"
---

## Goal
Compute the diff for a branch or PR, apply exclusion rules for lockfiles, generated files, and binaries, and output a structured list of changed hunks as JSON.

## Acceptance criteria
- [ ] Computes diff for a specified branch or PR
- [ ] Excludes lockfiles, generated files, and binary files
- [ ] Outputs a structured list of changed hunks as JSON
- [ ] Covered by unit tests with mocked git subprocess calls
