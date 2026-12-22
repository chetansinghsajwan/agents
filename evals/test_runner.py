"""Tests for running cases with a fake agent."""

import logging
from pathlib import Path

import pytest

from .agent import AgentError, AgentRun
from .discover import find_cases
from .log_format import FIELDS_ATTR
from .report import all_cases_passed, format_report, save_results
from .runner import run_cases


def talking_agent(**_: object) -> AgentRun:
    """An agent that always says hi."""
    return AgentRun(output="hi there", cost_usd=0.1)


def failing_agent(**_: object) -> AgentRun:
    """An agent whose run always fails."""
    raise AgentError("boom")


def run(*, repo: Path, agent):
    """Run every case of the demo repo and return the results."""
    return run_cases(
        cases=find_cases(root=repo),
        root=repo,
        run_dir=repo / "run",
        model="m",
        judge_model="j",
        jobs=2,
        agent=agent,
    )


def test_a_passing_case(repo: Path) -> None:
    [result] = run(repo=repo, agent=talking_agent)

    assert result.passed
    assert result.cost_usd == 0.1
    assert (result.workspace / ".claude" / "skills" / "demo" / "SKILL.md").is_file()
    assert "1/1 cases passed" in format_report(results=[result], rate=None)


def test_a_failed_assertion(repo: Path) -> None:
    [result] = run(repo=repo, agent=lambda **_: AgentRun(output="bye", cost_usd=0.0))

    assert not result.passed
    assert "contains: answer lacks 'hi'" in format_report(results=[result], rate=None)


def test_an_agent_failure_is_recorded_not_raised(repo: Path) -> None:
    [result] = run(repo=repo, agent=failing_agent)

    assert not result.passed
    assert result.error == "boom"
    assert "agent: boom" in format_report(results=[result], rate=None)


def test_saves_results_json(repo: Path) -> None:
    results = run(repo=repo, agent=talking_agent)

    saved = save_results(results=results, run_dir=repo / "run", rate=None)

    assert '"passed": true' in saved.read_text(encoding="utf-8")


def test_logs_each_step_before_it_runs(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    seen: list[str] = []

    def watching_agent(**_: object) -> AgentRun:
        """An agent that records what was logged before it started."""
        seen.extend(record.getMessage() for record in caplog.records)
        return AgentRun(output="hi", cost_usd=0.0)

    with caplog.at_level(logging.DEBUG):
        run(repo=repo, agent=watching_agent)

    assert seen == ["[1/1] case started", "workspace built", "agent started"]
    assert [record.getMessage() for record in caplog.records][-1] == "assertion started"
    assert {getattr(record, FIELDS_ATTR)["case"] for record in caplog.records} == {"demo/greet"}


def test_dry_run_never_calls_the_agent_and_costs_nothing(repo: Path) -> None:
    def forbidden_agent(**_: object) -> AgentRun:
        raise AssertionError("the agent must not run in a dry run")

    [result] = run_cases(
        cases=find_cases(root=repo),
        root=repo,
        run_dir=repo / "run",
        model="m",
        judge_model="j",
        jobs=1,
        agent=forbidden_agent,
        dry_run=True,
    )

    assert result.passed
    assert result.dry_run
    assert result.cost_usd == 0.0
    assert (result.workspace / ".claude" / "skills" / "demo" / "SKILL.md").is_file()
    assert format_report(results=[result], rate=None).startswith("DRY   demo/greet")
    assert "dry run" in format_report(results=[result], rate=None)


def test_dry_run_catches_an_invalid_regex(repo: Path) -> None:
    case_file = repo / "skills" / "demo" / "tests" / "cases" / "greet.toml"
    case_file.write_text(data='prompt = "p"\n[[assertions]]\ntype = "matches"\nvalue = "("\n', encoding="utf-8")

    [result] = run_cases(
        cases=find_cases(root=repo),
        root=repo,
        run_dir=repo / "run",
        model="m",
        judge_model="j",
        jobs=1,
        dry_run=True,
    )

    assert not result.passed
    assert "invalid regex" in format_report(results=[result], rate=None)


def run_repeated(*, repo: Path, agent, repeats: int):
    """Run the demo case several times."""
    return run_cases(
        cases=find_cases(root=repo),
        root=repo,
        run_dir=repo / "run",
        model="m",
        judge_model="j",
        jobs=1,
        agent=agent,
        repeats=repeats,
    )


def test_each_run_has_its_own_workspace(repo: Path) -> None:
    results = run_repeated(repo=repo, agent=talking_agent, repeats=3)

    assert [result.repeat for result in results] == [1, 2, 3]
    assert len({result.workspace for result in results}) == 3
    assert "run 2/3" in format_report(results=results, rate=None)


def test_a_case_passes_when_most_runs_pass(repo: Path) -> None:
    answers = iter(["hi", "bye", "hi"])

    results = run_repeated(repo=repo, agent=lambda **_: AgentRun(output=next(answers), cost_usd=0.0), repeats=3)

    assert all_cases_passed(results=results)
    report = format_report(results=results, rate=None)
    assert "FLAKY demo/greet: 2/3 runs passed" in report
    assert "1/1 cases passed over 3 runs" in report


def test_a_case_fails_when_most_runs_fail(repo: Path) -> None:
    answers = iter(["hi", "bye", "bye"])

    results = run_repeated(repo=repo, agent=lambda **_: AgentRun(output=next(answers), cost_usd=0.0), repeats=3)

    assert not all_cases_passed(results=results)
