---
title: "L1 per-function triage with SLM"
type: Story
parent: "14-epic-m2-slm-triage-repo-map"
labels: [area:slm, prio:p1]
milestone: "M2 SLM triage + repo map"
---

## Goal
Split changed code into functions using Tree-sitter, score each function with the SLM for review need, and pass only candidates to L3.

## Acceptance criteria
- [ ] Splits changed code into functions using Tree-sitter
- [ ] Scores each function with the SLM for review need
- [ ] Outputs a JSON list of scored functions and forwards only candidates to L3
