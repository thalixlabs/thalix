# thalix Architecture

`thalix` is structured as a four-layer pipeline (L0-L3) written in Python 3.12 with `uv`, separating deterministic analysis, SLM triage, overview synthesis, and deep review behind pluggable adapters.

## 1. Components and Layers

| Layer | Component | Responsibility | Recommended Backend |
| :--- | :--- | :--- | :--- |
| **L0** | Deterministic Scripts | Diff extraction, path exclusions, Tree-sitter parsing (TS/JS/Vue, Python), static measurements | Local Python / Tree-sitter |
| **L1** | SLM Triage | Per-function triage, repo map cache, measurement-backed `P3` findings | OpenAI-compatible SLM (14B+ or MoE) |
| **L2** | Overview Role | Cross-file context synthesis, architectural framing, effort-scoped briefing | Gemini (via CLI or API) |
| **L3** | Review Role | Final judgment, `P0`-`P3` findings, autonomous repo inspection | Claude (via CLI or API) |

## 2. Data Flow

```mermaid
flowchart TD
    A["PR / Branch Diff + Repo"] --> B["L0: Deterministic Scripts<br>(diff, exclusions, Tree-sitter, measurements)"]
    B --> C{"L1: SLM Configured?"}
    C -- Yes --> D["L1: SLM Triage + Repo Map Cache<br>(per-function triage, P3 with measurements)"]
    C -- No --> E["L2: Overview Role (Gemini)"]
    D --> E
    E --> F["L3: Review Role (Claude)<br>(P0-P3 findings, repo exploration)"]
    F --> G["Canonical JSON Report"]
    G --> H["Terminal Markdown"]
    G --> I["Self-Contained HTML Report"]
```

## 3. LLM Slot Adapters

Both L2 (overview) and L3 (review) are defined as role slots that accept any of the following adapters:
- **Claude Code CLI**
- **Antigravity CLI (`agy`)**
- **Pay-per-use API** (explicit opt-in; OpenRouter or direct API serves as emergency fallback)

All external subprocess and HTTP calls are kept injectable behind adapter interfaces so they can be tested with mocks.

### Subscription Usage-Limit Awareness

- Claude subscription usage limits operate on 5-hour and weekly windows.
- `thalix` tracks and respects usage-limit status before and during runs, avoiding silent exhaustion and allowing fallback or graceful deferral when limits are approached.

## 4. SLM Endpoint Contract

- **Interface**: A single OpenAI-compatible HTTP endpoint interface.
- **Model requirement**: Users bring their own 14B+ dense model or equivalent MoE model.
- **Reference options**:
  - A Google Colab T4 notebook for developer use.
  - A local Ollama service defined as an optional Docker Compose profile.
- **Authority**: L1 emits only `P3` findings backed by L0 measurements until per-angle precision clears the promotion threshold. `P0` and `P1` findings always pass through L3.

## 5. JSON Schema Concept for Findings

The canonical JSON output is the single source of truth for all downstream renderers. Conceptually, each finding record contains:

```json
{
  "id": "string",
  "angle": "correctness | design | redundancy | readability/tests/PR granularity | security | performance | operability | API compatibility",
  "severity": "P0 | P1 | P2 | P3",
  "confidence": 0.0,
  "source": "L1 | L3",
  "measurements": {
    "before": {},
    "after": {}
  },
  "where": "string",
  "what": "string",
  "why": "string",
  "how": "string",
  "alternatives": ["string (P0/P1 only)"],
  "when_to_use_each": "string (P0/P1 only)",
  "recommendation": "string (P0/P1 only)"
}
```

Top-level report metadata includes target ref, `--effort` level, output language, and recorded token usage per layer.

## 6. Report Generation

1. **JSON**: Written first as the canonical artifact.
2. **Terminal Markdown**: Rendered deterministically from the JSON report to `stdout`.
3. **HTML Report**: Rendered deterministically from the JSON report into a single self-contained HTML file (no external runtime assets required).

## 7. Dev Environment and Credential Persistence

- **Dev Container**: Supports both local Docker and GitHub Codespaces.
- **No baked-in AI CLIs**: No AI CLI is baked into the repository Dev Container image.
- **AI Instructions**: Canonical agent instructions live in `AGENTS.md`, with a one-line `CLAUDE.md` (`@AGENTS.md`).
- **Credential Persistence**: CLI logins persist across container rebuilds via a named Docker volume mounted at `~/.persist`. No credentials or `.env` secrets are stored in the repository.

## 8. CI and Distribution

- **Checks**: Every change must pass `uv run ruff check`, `uv run ruff format --check`, `uv run pyright`, and `uv run pytest`.
- **Deliverable**: A single container image published to GHCR.
- **Execution targets**: Local CLI first; GitHub Action immediately after MVP.
- **E2E Testing**: Playwright E2E tests are deferred to post-MVP.

## 9. Milestone Map

| Milestone | Scope |
| :--- | :--- |
| **M0** | Foundation: repo setup, Dev Container, `AGENTS.md`, CI checks (`ruff`, `pyright`, `pytest`), core schemas |
| **M1** | Minimal review: L0 scripts + L3 review role + JSON/Markdown output |
| **M2** | SLM triage + repo map cache (L1 OpenAI-compatible endpoint) |
| **M3** | Overview role (L2), `--effort` levels, token cap, single-file HTML report |
| **M4** | Evaluation harness (SZZ mining, precision ratings, token tracking) + knowledge-base container |
| **Post-MVP** | GitHub Action distribution, Playwright E2E, Phase 2 OSS knowledge-base mining, SLM angle promotion |
