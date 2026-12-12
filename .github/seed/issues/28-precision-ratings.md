---
title: "Per-finding rating for precision"
type: Story
parent: "25-epic-m4-evaluation-kb"
labels: [area:eval, prio:p2]
milestone: "M4 evaluation + knowledge-base container"
---

## Goal
Allow each finding to be rated as useful, noise, or wrong, and compute precision per angle and per severity to feed the SLM authority gate.

## Acceptance criteria
- [ ] Supports rating individual findings as `useful`, `noise`, or `wrong`
- [ ] Computes precision grouped by angle and by severity
- [ ] Outputs precision metrics in a format consumed by the SLM authority gate
