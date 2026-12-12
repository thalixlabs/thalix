# thalix

thalix is an AI code review CLI.
It reviews your changes using the LLM or local small language model (SLM) you already have.
It is built with Python 3.12 and uv, and licensed under Apache-2.0.
Backends are pluggable: a CLI (claude, agy), an API key, or a local OpenAI-compatible endpoint.
Anything you have not configured is simply reported as "not configured".

**Status: pre-alpha.** Expect breaking changes.

## Getting started

- Dev Container: open the folder in VS Code and run "Dev Containers: Reopen in Container".
- Codespaces: click Code > Codespaces > Create codespace on main.

Optional local SLM: `docker compose --profile ollama up -d`, then set `THALIX_SLM_URL=http://localhost:11434`.

## Check your environment

```
uv run thalix doctor
```

It checks git, `gh auth status`, LLM slots (claude CLI, agy CLI, API key env var) and the SLM endpoint (`GET $THALIX_SLM_URL/v1/models`). Missing items print "not configured" and exit 0; only a configured-but-broken item fails.