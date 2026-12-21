"""Tests for running cases with a fake agent."""

from pathlib import Path

from .agent import AgentError, AgentRun
from .discover import find_cases
from .report import format_report, save_results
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
    assert "1/1 passed" in format_report(results=[result])


def test_a_failed_assertion(repo: Path) -> None:
    [result] = run(repo=repo, agent=lambda **_: AgentRun(output="bye", cost_usd=0.0))

    assert not result.passed
    assert "contains: answer lacks 'hi'" in format_report(results=[result])


def test_an_agent_failure_is_recorded_not_raised(repo: Path) -> None:
    [result] = run(repo=repo, agent=failing_agent)

    assert not result.passed
    assert result.error == "boom"
    assert "agent: boom" in format_report(results=[result])


def test_saves_results_json(repo: Path) -> None:
    results = run(repo=repo, agent=talking_agent)

    saved = save_results(results=results, run_dir=repo / "run")

    assert '"passed": true' in saved.read_text(encoding="utf-8")
