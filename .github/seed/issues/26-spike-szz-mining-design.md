---
title: "Spike: SZZ mining design on OctopusScheduler history"
type: Spike
parent: "25-epic-m4-evaluation-kb"
labels: [area:eval, prio:p2]
milestone: "M4 evaluation + knowledge-base container"
---

## Goal
Design how bug-introducing commits are identified in OctopusScheduler git history using SZZ to build a recall ground-truth dataset.

## Questions to answer
- Which SZZ variant should be used?
- How should refactors and merge commits be handled?
- How will mined bug-introducing commits be labeled for ground truth?

## Acceptance criteria
- [ ] SZZ variant, refactor/merge handling, and labeling rules are documented in a design note
- [ ] Design is sufficient to implement `27-recall-eval-szz`
