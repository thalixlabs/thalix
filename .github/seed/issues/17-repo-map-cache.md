---
title: "Repo map cache"
type: Story
parent: "14-epic-m2-slm-triage-repo-map"
labels: [area:slm, prio:p1]
milestone: "M2 SLM triage + repo map"
---

## Goal
Build a per-file or per-symbol summary of the repository, cached on disk and invalidated by content hash.

## Acceptance criteria
- [ ] Generates per-file or per-symbol repository summaries
- [ ] Persists the repo map cache on disk
- [ ] Invalidates cached entries automatically when file content hashes change
