"""Fetch the unified diff of a GitHub pull request (the input of the changeset context).

We ask GitHub for the PR diff through `gh` instead of cloning the repository and
diffing refs. The target is usually a public OSS PR, often already merged, whose
branch may be gone; the PR diff is still available by number, and no clone or
fetch is needed. Other repositories' PRs are readable as long as the
authenticated user can read them.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Callable
from typing import Any

# The runner and the `which` lookup are parameters so tests can replace them.
# Nothing in this module calls the network directly, which keeps tests offline.
Runner = Callable[..., Any]  # subprocess.run compatible
Which = Callable[[str], str | None]

_REPO_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")


class DiffError(Exception):
    """Raised when a diff cannot be fetched.

    The message is meant for the end user: one short line, no traceback. The
    CLI prints it to stderr and exits non-zero, so no partial JSON or diff is
    ever printed on failure.
    """


def fetch_pr_diff(
    repo: str,
    pr: int,
    run: Runner = subprocess.run,
    which: Which = shutil.which,
) -> str:
    """Return the diff text for `pr` in `repo` (owner/name), exactly as gh prints it.

    Input is validated before any subprocess runs, so a typo fails fast and never
    reaches gh. A missing `gh` is reported as "not configured", not as a crash:
    gh is optional for the rest of the tool, and this matches how `doctor`
    reports it.
    """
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
