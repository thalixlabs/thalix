---
title: "M2: SLM triage and repo map"
type: Epic
parent: ""
labels: [area:slm, prio:p1]
milestone: "M2 SLM triage + repo map"
---

## Goal
Add L1 SLM per-function triage and a cached repo map backed by an OpenAI-compatible SLM client.

## Acceptance criteria
- [ ] OpenAI-compatible SLM client works with `/v1/chat/completions` (15-openai-compatible-slm-client)
- [ ] L1 per-function triage splits and scores changed functions (16-per-function-triage)
- [ ] Repo map cache stores and invalidates summaries by content hash (17-repo-map-cache)
- [ ] Precision-gated SLM authority enforces P3-only default (18-precision-gated-slm-authority)
- [ ] Colab T4 and SLM shortlist spikes are completed (19-spike-colab-t4-notebook, 20-spike-slm-shortlist-and-bench)
