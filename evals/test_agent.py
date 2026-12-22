"""Tests for running the CLI, with a fake `claude` script."""

import stat
from pathlib import Path

import pytest

from .agent import AgentError, run_agent


def fake_cli(*, folder: Path, script: str) -> str:
    """Write an executable shell script that stands in for `claude`, and return its path."""
    path = folder / "claude"
    path.write_text(data=f"#!/bin/sh\n{script}\n", encoding="utf-8")
    path.chmod(mode=path.stat().st_mode | stat.S_IEXEC)
    return str(path)


def ask(*, executable: str, cwd: Path, timeout_s: int = 5):
    """Run the agent with fixed arguments."""
    return run_agent(prompt="hi", cwd=cwd, model="m", tools=("Read",), timeout_s=timeout_s, executable=executable)


def test_returns_the_answer_and_cost(tmp_path: Path) -> None:
    cli = fake_cli(folder=tmp_path, script='echo \'{"type": "result", "result": "hello", "total_cost_usd": 0.25}\'')

    run = ask(executable=cli, cwd=tmp_path)

    assert (run.output, run.cost_usd) == ("hello", 0.25)


def test_sends_the_prompt_on_stdin_and_isolates_the_run(tmp_path: Path) -> None:
    log = tmp_path / "log"
    cli = fake_cli(
        folder=tmp_path, script=f'echo "$@" > {log}; cat >> {log}; echo \'{{"type": "result", "result": "x"}}\''
    )

    ask(executable=cli, cwd=tmp_path)

    logged = log.read_text(encoding="utf-8")
    assert "--setting-sources project" in logged
    assert "--tools Read" in logged
    assert "--allowedTools Read" in logged
    assert logged.rstrip().endswith("hi")


def test_reads_the_tools_and_skills_the_agent_called(tmp_path: Path) -> None:
    call = '{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "%s", "input": %s}]}}'
    events = [
        call % ("Skill", '{"skill": "demo"}'),
        call % ("Read", '{"file_path": "a"}'),
        (call % ("Bash", "{}")).replace('"type": "assistant"', '"type": "assistant", "parent_tool_use_id": "t1"'),
        "not json",
        '{"type": "result", "result": "ok"}',
    ]
    cli = fake_cli(folder=tmp_path, script="\n".join(f"echo '{event}'" for event in events))

    run = ask(executable=cli, cwd=tmp_path)

    assert run.tools_used == ("Skill", "Read")
    assert run.skills_loaded == ("demo",)


@pytest.mark.parametrize(
    ("script", "message"),
    [
        ("echo nope; exit 1", "unreadable output"),
        ('echo \'{"type": "result", "result": "bad", "is_error": true}\'', "bad"),
        ("sleep 5", "did not finish"),
    ],
)
def test_reports_a_failed_run(tmp_path: Path, script: str, message: str) -> None:
    cli = fake_cli(folder=tmp_path, script=script)

    with pytest.raises(AgentError, match=message):
        ask(executable=cli, cwd=tmp_path, timeout_s=1)


def test_reports_a_missing_cli(tmp_path: Path) -> None:
    with pytest.raises(AgentError, match="is Claude Code installed"):
        ask(executable=str(tmp_path / "missing"), cwd=tmp_path)
