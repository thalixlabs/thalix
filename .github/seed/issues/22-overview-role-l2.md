---
title: "L2 overview role (recommended: Gemini)"
type: Story
parent: "21-epic-m3-overview-effort-html"
labels: [area:llm, prio:p1]
milestone: "M3 overview role + effort + HTML"
---

## Goal
Run an L2 overview of the PR and repository context before L3 using a configured LLM slot, outputting structured JSON that feeds L3.

## Acceptance criteria
- [ ] Summarizes PR and repo context before L3 review
- [ ] Uses the LLM slot specified in configuration
- [ ] Outputs structured JSON consumed by L3
