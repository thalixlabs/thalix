---
title: "Findings JSON schema and terminal Markdown report"
type: Story
parent: "10-epic-m1-minimal-review"
labels: [area:report, prio:p0]
milestone: "M1 minimal review"
---

## Goal
Establish the findings JSON schema as the source of truth and render it to a terminal Markdown report.

## Acceptance criteria
- [ ] JSON schema includes severity (P0-P3), angle, confidence, location, description, suggestion, and measurements
- [ ] P0/P1 findings include all 7 fields; P2/P3 findings use 4 fields
- [ ] Terminal Markdown renderer formats findings cleanly from the JSON source of truth
