# Contributing to thalix

Thanks for your interest. thalix is pre-alpha, so the rules are light but firm.

- Open an issue before any big change and agree on the approach there.
- Keep pull requests small and focused on one issue; link it with `Closes #<number>`.
- Use Conventional Commits and branch names like `feat/<issue#>-slug`.
- PRs are squash merged.
- CI (`ci` job: ruff, pyright, pytest) must pass before merge.
- Never commit secrets.

## Development
Open the repo in the Dev Container (or a Codespace), then:

```
uv sync
uv run ruff check && uv run ruff format --check
uv run pyright
uv run pytest
```

## Dev environment and sign-in persistence

The devcontainer keeps sign-ins in a named Docker volume so they survive "Rebuild Container".

| Item | Value |
| --- | --- |
| Volume | `thalix-persist`, mounted at `~/.persist` |
| `gh` | `GH_CONFIG_DIR=~/.persist/gh` |

### AI CLIs

AI CLIs are not part of the repo devcontainer; contributors choose their own. The maintainer's public dotfiles ([m-nishi001/dotfiles](https://github.com/m-nishi001/dotfiles)) are one example. They:

- install `claude` and `agy`
- set `CLAUDE_CONFIG_DIR=~/.persist/claude`
- symlink `~/.gemini/antigravity-cli` to `~/.persist/agy`

With that setup, sign-in survives "Rebuild Container" (verified for `gh`, Claude Code and `agy`).

### First-time sign-in

1. `gh auth login` (web / device code)
2. `claude`
3. `agy login`

To verify persistence, run "Rebuild Container" and confirm `gh auth status`, `claude` and `agy` are still signed in without logging in again.

### Other machines and Codespaces

- Sign in once on each new PC or Codespace. Codespaces has been verified manually (the container starts and `thalix doctor` runs). Dotfiles come from your own GitHub account setting, so they are applied only if you enabled them.
- Never copy credential files between machines, into the repo, or to other tools. The `agy` terms forbid reusing credentials.

### Volume deletion

Deleting the `thalix-persist` volume signs you out of everything stored there. Sign in again with the steps above.

### Git identity

Use your GitHub noreply address for commits.
