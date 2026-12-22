"""Tests for the assertions."""

from pathlib import Path

import pytest

from .agent import AgentRun
from .case import Assertion, AssertionKind
from .checks import check
from .judge import Verdict


def run(
    *,
    kind: AssertionKind,
    output: str = "",
    tools: tuple[str, ...] = (),
    skills: tuple[str, ...] = (),
    value: str = "",
    path: str = "",
    workspace: Path,
    verdict: Verdict | None = None,
):
    """Run one assertion with a judge that returns the given verdict."""

    def judge(*, rubric: str) -> Verdict:
        assert verdict is not None
        return verdict

    return check(
        assertion=Assertion(kind=kind, value=value, path=path),
        run=AgentRun(output=output, cost_usd=0.0, tools_used=tools, skills_loaded=skills),
        workspace=workspace,
        judge=judge,
    )


@pytest.mark.parametrize(
    ("kind", "output", "value", "passed"),
    [
        (AssertionKind.CONTAINS, "a cat", "cat", True),
        (AssertionKind.CONTAINS, "a dog", "cat", False),
        (AssertionKind.NOT_CONTAINS, "a dog", "cat", True),
        (AssertionKind.NOT_CONTAINS, "a cat", "cat", False),
        (AssertionKind.MATCHES, "fix: a\nfeat: b", r"^feat: ", True),
        (AssertionKind.MATCHES, "my feat: b", r"^feat: ", False),
    ],
)
def test_text_assertions(tmp_path: Path, kind: AssertionKind, output: str, value: str, passed: bool) -> None:
    assert run(kind=kind, output=output, value=value, workspace=tmp_path).passed is passed


def test_file_assertions(tmp_path: Path) -> None:
    (tmp_path / "out.txt").write_text(data="hello", encoding="utf-8")

    assert run(kind=AssertionKind.FILE_EXISTS, path="out.txt", workspace=tmp_path).passed
    assert not run(kind=AssertionKind.FILE_EXISTS, path="nope.txt", workspace=tmp_path).passed
    assert run(kind=AssertionKind.FILE_CONTAINS, path="out.txt", value="ell", workspace=tmp_path).passed
    assert not run(kind=AssertionKind.FILE_CONTAINS, path="out.txt", value="xyz", workspace=tmp_path).passed
    assert "no file" in run(kind=AssertionKind.FILE_CONTAINS, path="nope.txt", value="x", workspace=tmp_path).detail


def test_command_assertion(tmp_path: Path) -> None:
    assert run(kind=AssertionKind.COMMAND, value="true", workspace=tmp_path).passed

    failed = run(kind=AssertionKind.COMMAND, value="echo boom >&2; exit 3", workspace=tmp_path)
    assert not failed.passed
    assert "exit 3" in failed.detail
    assert "boom" in failed.detail


def test_judge_assertion_uses_the_verdict(tmp_path: Path) -> None:
    verdict = Verdict(passed=False, reason="too long", cost_usd=0.5)

    outcome = run(kind=AssertionKind.JUDGE, value="be short", workspace=tmp_path, verdict=verdict)

    assert (outcome.passed, outcome.detail, outcome.cost_usd) == (False, "too long", 0.5)


@pytest.mark.parametrize(
    ("kind", "value", "skills", "passed"),
    [
        (AssertionKind.SKILL_LOADED, "demo", ("demo",), True),
        (AssertionKind.SKILL_LOADED, "demo", ("plugin:demo",), True),
        (AssertionKind.SKILL_LOADED, "demo", ("other",), False),
        (AssertionKind.SKILL_LOADED, "demo", (), False),
        (AssertionKind.SKILL_NOT_LOADED, "demo", (), True),
        (AssertionKind.SKILL_NOT_LOADED, "demo", ("demo",), False),
    ],
)
def test_skill_assertions(
    tmp_path: Path, kind: AssertionKind, value: str, skills: tuple[str, ...], passed: bool
) -> None:
    assert run(kind=kind, value=value, skills=skills, workspace=tmp_path).passed is passed


@pytest.mark.parametrize(
    ("kind", "value", "tools", "passed"),
    [
        (AssertionKind.TOOL_USED, "Write", ("Read", "Write"), True),
        (AssertionKind.TOOL_USED, "Edit", ("Read", "Write"), False),
        (AssertionKind.TOOL_ORDER, "Read,Write", ("Read", "Grep", "Write"), True),
        (AssertionKind.TOOL_ORDER, "Read, Write", ("Read", "Write"), True),
        (AssertionKind.TOOL_ORDER, "Write,Read", ("Read", "Write"), False),
        (AssertionKind.TOOL_ORDER, "Read,Read", ("Read",), False),
    ],
)
def test_tool_assertions(tmp_path: Path, kind: AssertionKind, value: str, tools: tuple[str, ...], passed: bool) -> None:
    assert run(kind=kind, value=value, tools=tools, workspace=tmp_path).passed is passed
