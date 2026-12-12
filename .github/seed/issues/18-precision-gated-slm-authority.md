---
title: "SLM authority: P3 only, promoted per angle by measured precision"
type: Story
parent: "14-epic-m2-slm-triage-repo-map"
labels: [area:slm, prio:p2]
milestone: "M2 SLM triage + repo map"
---

## Goal
Restrict SLM-only findings to P3 by default, allowing per-angle promotion only when measured precision exceeds a configured threshold, while P0 and P1 always go through the LLM.

## Acceptance criteria
- [ ] SLM findings are accepted only at P3 initially
- [ ] Per-angle promotion requires measured precision above a configured threshold
- [ ] P0 and P1 findings always route through the LLM
