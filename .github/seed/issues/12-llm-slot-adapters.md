---
title: "LLM slot adapters: Claude Code CLI, agy, pay-per-use API"
type: Story
parent: "10-epic-m1-minimal-review"
labels: [area:llm, prio:p0]
milestone: "M1 minimal review"
---

## Goal
Define a single LLM adapter interface with three implementations (Claude Code CLI, agy, and pay-per-use API) that return response text and usage when available.

## Acceptance criteria
- [ ] One adapter interface with implementations for Claude Code CLI, agy, and pay-per-use API
- [ ] Each call returns text plus usage metadata when available
- [ ] Missing CLI or API key marks the slot as unavailable rather than crashing
- [ ] External subprocess and HTTP calls are injectable and unit-tested
