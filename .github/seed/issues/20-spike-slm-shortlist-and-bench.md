---
title: "Spike: SLM shortlist and thalix bench-slm"
type: Spike
parent: "14-epic-m2-slm-triage-repo-map"
labels: [area:slm, prio:p1]
milestone: "M2 SLM triage + repo map"
---

## Goal
Evaluate the SLM shortlist (Qwen3.6-35B-A3B as default candidate, gpt-oss-20b as lightweight, Qwen3.6-27B as high accuracy) and define the `thalix bench-slm` command.

## Questions to answer
- Which shortlisted model fits T4 16 GB at Q4?
- Which model hits the precision bar on labeled findings?
- What inputs and metrics (latency, tokens/s, precision) should `thalix bench-slm` report?

## Acceptance criteria
- [ ] Shortlist models are evaluated against T4 16 GB Q4 constraints and precision bar
- [ ] `thalix bench-slm` command inputs and output metrics are specified
