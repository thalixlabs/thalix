"""Tests for thalix.changeset.gh."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest

from thalix.changeset.gh import DiffError, fetch_pr_diff


@dataclass
class FakeCompletedProcess:
    returncode: int = 0
    stdout: str = ""
    stderr: str = ""


def _fake_which_found(_: str) -> str | None:
    return "/usr/bin/gh"


def _fake_which_missing(_: str) -> str | None:
    return None


def test_fetch_pr_diff_success() -> None:
    expected_diff = "diff --git a/foo.py b/foo.py\n+print('hi')\n"
    recorded: dict[str, Any] = {}

    def fake_run(cmd: list[str], **kwargs: Any) -> FakeCompletedProcess:
        recorded["cmd"] = cmd
        recorded["kwargs"] = kwargs
        return FakeCompletedProcess(returncode=0, stdout=expected_diff)

    result = fetch_pr_diff("owner/repo", 40, run=fake_run, which=_fake_which_found)

    assert result == expected_diff
    assert recorded["cmd"] == ["gh", "pr", "diff", "40", "--repo", "owner/repo"]
    assert recorded["kwargs"] == {"capture_output": True, "text": True, "timeout": 60}


@pytest.mark.parametrize("repo", ["", "owner", "owner/repo/extra", "owner/", "/repo", "a b/c"])
def test_fetch_pr_diff_invalid_repo(repo: str) -> None:
    with pytest.raises(DiffError):
        fetch_pr_diff(repo, 1, run=lambda *a, **kw: FakeCompletedProcess(), which=_fake_which_found)


@pytest.mark.parametrize("pr", [0, -1, -100])
def test_fetch_pr_diff_invalid_pr(pr: int) -> None:
    with pytest.raises(DiffError):
        fetch_pr_diff(
            "owner/repo",
            pr,
            run=lambda *a, **kw: FakeCompletedProcess(),
            which=_fake_which_found,
        )


def test_fetch_pr_diff_gh_missing() -> None:
    with pytest.raises(DiffError, match="not configured"):
        fetch_pr_diff(
            "owner/repo",
            40,
            run=lambda *a, **kw: FakeCompletedProcess(),
            which=_fake_which_missing,
        )


def test_fetch_pr_diff_nonzero_exit() -> None:
    def fake_run(*_args: Any, **_kwargs: Any) -> FakeCompletedProcess:
        return FakeCompletedProcess(
            returncode=1,
            stderr="  pull request not found\nmore details here\n",
        )

    with pytest.raises(DiffError, match=r"^pull request not found$"):
        fetch_pr_diff("owner/repo", 40, run=fake_run, which=_fake_which_found)
