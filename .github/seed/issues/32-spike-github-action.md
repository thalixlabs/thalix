---
title: "Spike: GitHub Action distribution"
type: Spike
parent: "31-epic-post-mvp"
labels: [area:infra, prio:p3]
milestone: "Post-MVP"
---

## Goal
Design how thalix can run as a GitHub Action from a GHCR container image right after MVP.

## Questions to answer
- What inputs should the GitHub Action accept?
- How should secrets and API keys be handled safely?
- What is the cost and usage-limit behavior on GitHub-hosted runners?

## Acceptance criteria
- [ ] Action inputs, secrets handling, and runner cost/usage behavior are documented
- [ ] Recommendation for GHCR image distribution is recorded
