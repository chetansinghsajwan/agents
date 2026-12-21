"""Tests for the command line, through typer's test runner. None of them calls an agent."""

import pytest
from typer.testing import CliRunner

from . import cli
from .cli import app
from .rates import Rate, RateError

runner = CliRunner()


def test_list_prints_the_cases() -> None:
    result = runner.invoke(app, ["--list", "--skill", "writing-commit-messages"])

    assert result.exit_code == 0
    assert "writing-commit-messages/fix-type" in result.output


def test_an_unknown_skill_exits_2() -> None:
    result = runner.invoke(app, ["--list", "--skill", "no-such-skill"])

    assert result.exit_code == 2
    assert "no skill named" in result.output


def test_an_unknown_log_level_exits_2() -> None:
    result = runner.invoke(app, ["--list", "--log", "loud"])

    assert result.exit_code == 2


def test_log_accepts_any_case_and_the_env_var() -> None:
    assert runner.invoke(app, ["--list", "--log", "DEBUG"]).exit_code == 0
    assert runner.invoke(app, ["--list"], env={"LOG_LEVEL": "warn"}).exit_code == 0
    assert runner.invoke(app, ["--list"], env={"LOG_LEVEL": "loud"}).exit_code == 2


def test_jobs_must_be_positive() -> None:
    assert runner.invoke(app, ["--list", "--jobs", "0"]).exit_code == 2


def test_a_failed_rate_fetch_exits_2_and_names_the_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    def unreachable() -> Rate:
        raise RateError("cannot fetch the exchange rate")

    monkeypatch.setattr(cli, "fetch_usd_inr", unreachable)

    result = runner.invoke(app, ["--skill", "writing-commit-messages"])

    assert result.exit_code == 2
    assert "--usd-inr" in result.output
