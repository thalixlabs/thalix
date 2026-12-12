---
title: "SLM client for any OpenAI-compatible endpoint"
type: Story
parent: "14-epic-m2-slm-triage-repo-map"
labels: [area:slm, prio:p1]
milestone: "M2 SLM triage + repo map"
---

## Goal
Implement an SLM client using `/v1/chat/completions` configured via base URL, model name, and key from config or environment variables.

## Acceptance criteria
- [ ] Reads base URL, model name, and API key from config or environment variables
- [ ] Calls `/v1/chat/completions` and works with Colab, Ollama, or any OpenAI-compatible server
- [ ] Unconfigured endpoint reports "not configured" cleanly
- [ ] HTTP transport is injectable and tested with mocks
