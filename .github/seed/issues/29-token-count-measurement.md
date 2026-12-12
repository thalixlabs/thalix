---
title: "Token count per run and per finding"
type: Story
parent: "25-epic-m4-evaluation-kb"
labels: [area:eval, prio:p2]
milestone: "M4 evaluation + knowledge-base container"
---

## Goal
Record input and output token counts per call, per run, and per finding from adapter usage metadata where available.

## Acceptance criteria
- [ ] Records input and output tokens per LLM/SLM call and aggregated per run
- [ ] Associates token usage with findings where applicable
- [ ] Handles adapters that do not report usage gracefully
