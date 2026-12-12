---
title: "thalix doctor: check tools and endpoints"
type: Story
parent: "01-epic-m0-foundation"
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Implement `thalix doctor` to check availability of required tools, CLI logins, API key presence, and the SLM `/v1/models` endpoint without failing on unconfigured items.

## Acceptance criteria
- [ ] Checks git, gh auth, claude CLI, agy CLI, API key presence, and SLM endpoint `/v1/models`
- [ ] Missing or unconfigured items report "not configured" and do not fail the command
- [ ] Never reads or prints credential values
- [ ] External subprocess and HTTP calls are injectable and covered by unit tests
