"""Fetch pull request diffs via the GitHub CLI."""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Callable
from typing import Any

Runner = Callable[..., Any]  # subprocess.run compatible
Which = Callable[[str], str | None]

_REPO_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")


class DiffError(Exception):
    """Raised when fetching a pull request diff fails."""


def fetch_pr_diff(
    repo: str,
    pr: int,
    run: Runner = subprocess.run,
    which: Which = shutil.which,
) -> str:
    """Fetch the diff for a GitHub pull request using `gh pr diff`."""
    if not _REPO_RE.fullmatch(repo):
        raise DiffError(f"invalid repository format: {repo!r} (expected owner/name)")
    if isinstance(pr, bool) or not isinstance(pr, int) or pr <= 0:
        raise DiffError(f"invalid pull request number: {pr!r} (expected positive integer)")
    if which("gh") is None:
        raise DiffError("not configured: gh is not installed")

    proc = run(
        ["gh", "pr", "diff", str(pr), "--repo", repo],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if proc.returncode != 0:
        stderr = (proc.stderr or "").strip()
        first_line = stderr.splitlines()[0] if stderr else "gh pr diff failed"
        raise DiffError(first_line)

    return proc.stdout
