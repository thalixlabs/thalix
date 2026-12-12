from typer.testing import CliRunner

from thalix import cli
from thalix.changeset.gh import DiffError


def test_diff_prints_fetched_text(monkeypatch) -> None:
    calls: list[tuple[str, int]] = []

    def fake_fetch(repo: str, pr: int) -> str:
        calls.append((repo, pr))
        return "diff --git a/x b/x\n"

    monkeypatch.setattr(cli, "fetch_pr_diff", fake_fetch)
    result = CliRunner().invoke(cli.app, ["diff", "--repo", "owner/name", "--pr", "40"])

    assert result.exit_code == 0
    assert result.stdout == "diff --git a/x b/x\n"
    assert calls == [("owner/name", 40)]


def test_diff_error_exits_nonzero_with_message(monkeypatch) -> None:
    def fake_fetch(repo: str, pr: int) -> str:
        raise DiffError("not configured: gh is not installed")

    monkeypatch.setattr(cli, "fetch_pr_diff", fake_fetch)
    result = CliRunner().invoke(cli.app, ["diff", "--repo", "owner/name", "--pr", "40"])

    assert result.exit_code == 1
    assert "not configured" in result.output
