from types import SimpleNamespace

import httpx
from typer.testing import CliRunner

from thalix import cli


def proc(code: int = 0, out: str = "") -> SimpleNamespace:
    return SimpleNamespace(returncode=code, stdout=out, stderr="")


def test_git_missing_is_not_configured() -> None:
    r = cli.check_git(run=lambda *a, **k: proc(), which=lambda _: None)
    assert r.status == cli.NOT_CONFIGURED and not r.failed


def test_git_ok() -> None:
    r = cli.check_git(run=lambda *a, **k: proc(0, "git version 2"), which=lambda _: "/git")
    assert r.status == cli.OK


def test_git_broken_fails() -> None:
    r = cli.check_git(run=lambda *a, **k: proc(1), which=lambda _: "/git")
    assert r.failed


def test_gh_not_installed() -> None:
    assert cli.check_gh_auth(which=lambda _: None).status == cli.NOT_CONFIGURED


def test_gh_not_logged_in_is_not_configured() -> None:
    r = cli.check_gh_auth(run=lambda *a, **k: proc(1), which=lambda _: "/gh")
    assert r.status == cli.NOT_CONFIGURED


def test_gh_ok() -> None:
    r = cli.check_gh_auth(run=lambda *a, **k: proc(0), which=lambda _: "/gh")
    assert r.status == cli.OK


def test_cli_slot_missing() -> None:
    assert cli.check_cli_slot("claude", which=lambda _: None).status == cli.NOT_CONFIGURED


def test_cli_slot_broken() -> None:
    r = cli.check_cli_slot("agy", run=lambda *a, **k: proc(2), which=lambda _: "/agy")
    assert r.failed


def test_api_key() -> None:
    assert cli.check_api_key({}).status == cli.NOT_CONFIGURED
    assert cli.check_api_key({"ANTHROPIC_API_KEY": "x"}).status == cli.OK


def test_slm_unset() -> None:
    assert cli.check_slm({}).status == cli.NOT_CONFIGURED


def test_slm_ok_and_url() -> None:
    seen: list[str] = []

    def get(url: str, **_: object) -> SimpleNamespace:
        seen.append(url)
        return SimpleNamespace(status_code=200)

    r = cli.check_slm({"THALIX_SLM_URL": "http://h:1/"}, get=get)
    assert r.status == cli.OK and seen == ["http://h:1/v1/models"]


def test_slm_unreachable_fails() -> None:
    def get(url: str, **_: object) -> SimpleNamespace:
        raise httpx.ConnectError("boom")

    assert cli.check_slm({"THALIX_SLM_URL": "http://h"}, get=get).failed


def test_slm_http_error_fails() -> None:
    r = cli.check_slm(
        {"THALIX_SLM_URL": "http://h"}, get=lambda *a, **k: SimpleNamespace(status_code=500)
    )
    assert r.failed


def test_doctor_exit_zero_when_nothing_configured(monkeypatch) -> None:
    nc = cli.CheckResult("x", cli.NOT_CONFIGURED)
    monkeypatch.setattr(cli, "run_checks", lambda: [nc])
    result = CliRunner().invoke(cli.app, ["doctor"])
    assert result.exit_code == 0 and "not configured" in result.output


def test_doctor_exit_nonzero_on_failure(monkeypatch) -> None:
    monkeypatch.setattr(cli, "run_checks", lambda: [cli.CheckResult("x", cli.FAIL, "bad")])
    assert CliRunner().invoke(cli.app, ["doctor"]).exit_code == 1
