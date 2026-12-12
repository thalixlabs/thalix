"""thalix command line interface."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import httpx
import typer

from thalix.changeset.diff import build_changeset
from thalix.changeset.gh import DiffError, fetch_pr_diff

app = typer.Typer(help="thalix: AI code review CLI.", no_args_is_help=True)

OK = "ok"
NOT_CONFIGURED = "not configured"
FAIL = "FAIL"

Runner = Callable[..., Any]  # subprocess.run compatible
HttpGet = Callable[..., Any]  # httpx.get compatible
Which = Callable[[str], str | None]

API_KEY_VARS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY")


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    detail: str = ""

    @property
    def failed(self) -> bool:
        return self.status == FAIL


def check_git(run: Runner = subprocess.run, which: Which = shutil.which) -> CheckResult:
    if which("git") is None:
        return CheckResult("git", NOT_CONFIGURED)
    try:
        proc = run(["git", "--version"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as exc:
        return CheckResult("git", FAIL, str(exc))
    if proc.returncode != 0:
        return CheckResult("git", FAIL, "git --version failed")
    return CheckResult("git", OK, proc.stdout.strip())


def check_gh_auth(run: Runner = subprocess.run, which: Which = shutil.which) -> CheckResult:
    if which("gh") is None:
        return CheckResult("gh auth", NOT_CONFIGURED, "gh not installed")
    try:
        proc = run(["gh", "auth", "status"], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError) as exc:
        return CheckResult("gh auth", FAIL, str(exc))
    if proc.returncode != 0:
        # Installed but not logged in: nothing is configured yet, not an error.
        return CheckResult("gh auth", NOT_CONFIGURED, "run `gh auth login`")
    return CheckResult("gh auth", OK)


def check_cli_slot(
    name: str, run: Runner = subprocess.run, which: Which = shutil.which
) -> CheckResult:
    label = f"LLM: {name} CLI"
    if which(name) is None:
        return CheckResult(label, NOT_CONFIGURED)
    try:
        proc = run([name, "--version"], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError) as exc:
        return CheckResult(label, FAIL, str(exc))
    if proc.returncode != 0:
        return CheckResult(label, FAIL, f"`{name} --version` exited {proc.returncode}")
    return CheckResult(label, OK, (proc.stdout or "").strip())


def check_api_key(env: dict[str, str] | None = None) -> CheckResult:
    environ = os.environ if env is None else env
    found = [v for v in API_KEY_VARS if environ.get(v)]
    if not found:
        return CheckResult("LLM: API key", NOT_CONFIGURED, "/".join(API_KEY_VARS))
    return CheckResult("LLM: API key", OK, ", ".join(found))


def check_slm(env: dict[str, str] | None = None, get: HttpGet = httpx.get) -> CheckResult:
    environ = os.environ if env is None else env
    url = environ.get("THALIX_SLM_URL", "").strip().rstrip("/")
    if not url:
        return CheckResult("SLM endpoint", NOT_CONFIGURED, "THALIX_SLM_URL unset")
    try:
        resp = get(f"{url}/v1/models", timeout=5.0)
    except httpx.HTTPError as exc:
        return CheckResult("SLM endpoint", FAIL, f"{url}: {exc}")
    if resp.status_code != 200:
        return CheckResult("SLM endpoint", FAIL, f"{url}: HTTP {resp.status_code}")
    return CheckResult("SLM endpoint", OK, url)


def run_checks() -> list[CheckResult]:
    return [
        check_git(),
        check_gh_auth(),
        check_cli_slot("claude"),
        check_cli_slot("agy"),
        check_api_key(),
        check_slm(),
    ]


@app.callback()
def main() -> None:
    """thalix: AI code review CLI."""


@app.command()
def doctor() -> None:
    """Check the local environment. Missing items are not errors; broken ones are."""
    results = run_checks()
    for r in results:
        suffix = f" ({r.detail})" if r.detail else ""
        typer.echo(f"{r.name}: {r.status}{suffix}")
    if any(r.failed for r in results):
        raise typer.Exit(code=1)


@app.command()
def diff(
    repo: str = typer.Option(..., "--repo", help="Repository as owner/name."),
    pr: int = typer.Option(..., "--pr", help="Pull request number."),
) -> None:
    """Print the changeset of a GitHub pull request as JSON.

    Output is written to stdout as JSON. Errors go to stderr with exit code 1,
    and nothing is written to stdout on failure.
    """
    # Keep this command a thin wrapper: validation, fetching, and parsing live
    # in changeset, so the CLI only maps errors to an exit code.
    try:
        text = fetch_pr_diff(repo, pr)
        result = build_changeset(text, repo=repo, pr=pr)
    except DiffError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    except ValueError as exc:
        typer.echo(f"invalid diff: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    app()
