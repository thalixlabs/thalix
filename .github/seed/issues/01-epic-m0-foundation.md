---
title: "M0: foundation and development workflow"
type: Epic
parent: ""
labels: [area:infra, prio:p0]
milestone: "M0 foundation"
---

## Goal
Put the rough development environment and workflow in place so contributors and AI agents can build, test, and open PRs consistently.

## Acceptance criteria
- [ ] Dev Container builds and runs locally and in GitHub Codespaces (02-devcontainer)
- [ ] Python project skeleton with Typer CLI and smoke test passes (03-python-skeleton)
- [ ] `thalix doctor` reports tool and endpoint availability safely (04-thalix-doctor)
- [ ] CI workflow runs ruff, pyright, and pytest on PRs and main (05-ci-workflow)
- [ ] Repo docs, templates, and `.gitignore` are in place (06-repo-docs-templates)
- [ ] Login persistence documentation is written (07-cli-login-persistence-docs)
