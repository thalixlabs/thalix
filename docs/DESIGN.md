# thalix Design

`thalix` is an open-source CLI tool (Apache-2.0, public from the start) that provides a senior-engineer-level review of a PR or branch diff with the whole repository read as context. Deterministic scripts and a small language model (SLM) handle heavy preprocessing and triage; a frontier LLM is invoked only where judgment is required.

## 1. Goals

- **Whole-repo context**: Evaluate a PR or branch diff against the entire codebase rather than in isolation.
- **High signal at low cost**: Aim for roughly $0 per run on the default path (user-supplied SLM on own hardware + subscription CLIs), with pay-per-use APIs as an explicit opt-in.
- **Structured, actionable findings**: Produce findings that both human engineers and coding agents can act on directly.
- **Usage-limit awareness**: Respect subscription rate limits (such as Claude 5-hour and weekly windows) and support explicit spend controls.
- **Single deliverable**: Distribute via a GHCR container image, targeting local CLI usage first and a GitHub Action immediately after MVP.

## 2. Non-Goals

- Replacing deterministic linters, formatters, or type checkers (`ruff`, `pyright`, etc.).
- Baking proprietary AI CLIs or credentials into the repository or its Dev Container.
- Building a hosted SaaS review platform.
- Supporting languages outside TypeScript/JavaScript/Vue and Python in the MVP Tree-sitter parser.
- Running Playwright E2E browser verification in the MVP (deferred to post-MVP).

## 3. User-Facing Behavior

1. The user runs `thalix` against a target PR or branch diff inside a repository.
2. `thalix` reads `.thalix.yaml` (if present) and automatically loads `AGENTS.md` and `CLAUDE.md` for repository conventions.
3. Unconfigured optional components (e.g., an unconfigured SLM endpoint or optional role) are reported as `"not configured"`, not as errors.
4. The pipeline runs L0 (deterministic scripts) -> L1 (SLM triage, if configured) -> L2 (overview role) -> L3 (review role), respecting `--effort` and any configured token cap.
5. `thalix` writes a structured JSON report as the source of truth, then renders terminal Markdown and a single self-contained HTML report in the configured output language (default `en`).
6. Actual token usage is recorded per run.

## 4. Findings Model

### Review Angles

`thalix` evaluates changes across eight angles:

| Angle | Focus |
| :--- | :--- |
| `correctness` | Logic bugs, edge cases, state inconsistencies |
| `design` | Architecture, layer boundaries, abstractions |
| `redundancy` | Duplicated logic, dead code, unnecessary complexity |
| `readability/tests/PR granularity` | Naming, clarity, test coverage, scope of the PR |
| `security` | Auth, input validation, secret handling, injection |
| `performance` | Algorithmic complexity, I/O, unnecessary work |
| `operability` | Logging, error handling, observability, failure modes |
| `API compatibility` | Breaking changes, contracts, versioning |

### Severity, Confidence, and Measurements

Every finding includes:
- **Severity**: `P0` (critical/blocker), `P1` (high), `P2` (medium), `P3` (low/nit).
- **Confidence**: Model or rule confidence score.
- **Measurements**: Before/after quantitative metrics where applicable (e.g., line counts, cyclomatic complexity, duplication count).

### Finding Structure

| Severity | Required Fields |
| :--- | :--- |
| `P0`, `P1` | All 7 items: `Where`, `What`, `Why`, `How`, `Alternatives`, `When to Use Each`, `Recommendation for This Case` |
| `P2`, `P3` | 4 items: `Where`, `What`, `Why`, `How` |

### SLM Authority

- Initially, the SLM may only emit `P3` findings, and only when backed by L0 measurements.
- `P0` and `P1` findings always go through the LLM.
- SLM authority may be promoted per angle once measured precision clears a defined threshold.

## 5. Effort Levels

Spend and depth are controlled via `--effort <level>` (default `medium`) and an optional token cap:

| Level | Behavior |
| :--- | :--- |
| `low` | Minimal context expansion; fast triage and review |
| `medium` | Default balanced depth across diff and related callers |
| `high` | Deeper cross-file exploration and broader repo context |
| `max` | Maximum allowed context and thoroughness within token cap |

Actual token usage is recorded for every run regardless of effort level.

## 6. Output Formats

- **JSON**: Canonical source of truth containing metadata, usage stats, measurements, and all findings.
- **Terminal Markdown**: Rendered from the JSON report to `stdout` for immediate local feedback.
- **HTML Report**: A single self-contained HTML file generated from the JSON report for sharing and inspection.
- **Language**: Output language is configurable (default `en`).

## 7. Configuration

- **`.thalix.yaml`**: Repository-level configuration for effort defaults, output language, excluded paths, angle overrides, token caps, and endpoint/slot settings.
- **`AGENTS.md` / `CLAUDE.md`**: Automatically read from the target repository to incorporate project-specific rules and conventions.
- **Environment variables**: Used for secrets and API keys; never stored in `.thalix.yaml` or the repository.

## 8. Evaluation Approach

Quality and cost are tracked empirically using three signals:
- **Recall**: SZZ mining of `OctopusScheduler` commit history to test whether known bug-introducing changes are caught.
- **Precision**: Per-finding human ratings to measure false-positive rates per angle and severity.
- **Cost**: Recorded token count per run across L1, L2, and L3.

## 9. Knowledge Base

- **MVP**: A container-packaged knowledge base using a defined format, tag/keyword search, and hand-written rules.
- **Phase 2**: Mining review patterns from open-source repositories.
- **Vector DB**: Storage/retrieval backend beyond tag/keyword search is deferred.

## 10. Open Decisions

- **Trademark check**: Complete trademark clearance for the name `thalix` before public launch.
- **SLM promotion thresholds**: Define the exact measured precision threshold required to promote SLM authority per angle beyond `P3`.
- **Vector DB selection**: Decide whether and which vector database to adopt for Phase 2 knowledge base retrieval.
- **Token cap defaults**: Determine default token caps per `--effort` level once baseline measurements are collected.
