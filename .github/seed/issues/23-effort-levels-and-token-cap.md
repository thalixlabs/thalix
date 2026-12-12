---
title: "--effort low|medium|high|max with optional token cap"
type: Story
parent: "21-epic-m3-overview-effort-html"
labels: [area:llm, prio:p1]
milestone: "M3 overview role + effort + HTML"
---

## Goal
Add `--effort` levels (`low`, `medium`, `high`, `max`, defaulting to `medium`) and an optional token cap to control which items and angles run and record actual usage in JSON.

## Acceptance criteria
- [ ] `--effort` supports `low`, `medium` (default), `high`, and `max`
- [ ] Each level configures which items, angles, and budget are used
- [ ] Optional token cap stops the run when reached
- [ ] Actual usage per run is recorded in the JSON output
