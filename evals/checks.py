"""Runs a case's assertions against the agent's answer and the files it left behind."""

import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from .case import Assertion, AssertionKind
from .cost import Usage
from .judge import Verdict

# Grades an answer against a rubric, called as `judge(rubric=...)`. Injected so tests need no model.
Judge = Callable[..., Verdict]

_COMMAND_TIMEOUT_S: int = 60


@dataclass(frozen=True)
class Outcome:
    """The result of one assertion.

    Attributes:
        assertion: The assertion that ran.
        passed: Whether it held.
        detail: Why it failed, or what the judge said. Empty for a plain pass.
        cost_usd: What the check cost, which is only more than zero for a judge.
        usage: The tokens the check used, which is only more than zero for a judge.
    """

    assertion: Assertion
    passed: bool
    detail: str = ""
    cost_usd: float = 0.0
    usage: Usage = field(default_factory=Usage)


def check(*, assertion: Assertion, output: str, workspace: Path, judge: Judge) -> Outcome:
    """Run one assertion.

    Args:
        assertion: What to check.
        output: The agent's final answer.
        workspace: The folder the agent worked in.
        judge: Grades the answer against a rubric, for `judge` assertions.

    Returns:
        Whether the assertion held, and why not when it did not.

    Example:
        >>> a = Assertion(kind=AssertionKind.CONTAINS, value="hi")
        >>> check(assertion=a, output="oh hi", workspace=Path("."), judge=lambda *, rubric: None).passed
        True
    """
    kind = assertion.kind

    if kind is AssertionKind.CONTAINS:
        return _result(
            assertion=assertion,
            passed=assertion.value in output,
            detail=f"answer lacks {assertion.value!r}",
        )

    if kind is AssertionKind.NOT_CONTAINS:
        return _result(
            assertion=assertion,
            passed=assertion.value not in output,
            detail=f"answer holds {assertion.value!r}",
        )

    if kind is AssertionKind.MATCHES:
        found = re.search(pattern=assertion.value, string=output, flags=re.MULTILINE)
        return _result(
            assertion=assertion,
            passed=found is not None,
            detail=f"answer does not match /{assertion.value}/",
        )

    if kind is AssertionKind.FILE_EXISTS:
        return _result(
            assertion=assertion,
            passed=(workspace / assertion.path).is_file(),
            detail=f"no file {assertion.path}",
        )

    if kind is AssertionKind.FILE_CONTAINS:
        file = workspace / assertion.path
        if not file.is_file():
            return Outcome(assertion=assertion, passed=False, detail=f"no file {assertion.path}")
        return _result(
            assertion=assertion,
            passed=assertion.value in file.read_text(encoding="utf-8"),
            detail=f"{assertion.path} lacks {assertion.value!r}",
        )

    if kind is AssertionKind.COMMAND:
        return _run_command(assertion=assertion, workspace=workspace)

    verdict = judge(rubric=assertion.value)
    return Outcome(
        assertion=assertion,
        passed=verdict.passed,
        detail=verdict.reason,
        cost_usd=verdict.cost_usd,
        usage=verdict.usage,
    )


def _result(*, assertion: Assertion, passed: bool, detail: str) -> Outcome:
    """Build an outcome that carries its failure detail only when it failed."""
    return Outcome(assertion=assertion, passed=passed, detail="" if passed else detail)


def _run_command(*, assertion: Assertion, workspace: Path) -> Outcome:
    """Run a shell command in the workspace and pass when it exits 0."""
    # The command comes from a case file committed to this repo, never from the agent or a user, so a
    # shell is the point: a case writes a pipeline.
    try:
        done = subprocess.run(
            args=assertion.value,
            shell=True,  # nosemgrep: python.lang.security.audit.subprocess-shell-true.subprocess-shell-true
            cwd=workspace,
            capture_output=True,
            text=True,
            timeout=_COMMAND_TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return Outcome(assertion=assertion, passed=False, detail=f"command ran over {_COMMAND_TIMEOUT_S}s")

    if done.returncode == 0:
        return Outcome(assertion=assertion, passed=True)
    tail = (done.stderr.strip() or done.stdout.strip())[-200:]
    return Outcome(assertion=assertion, passed=False, detail=f"exit {done.returncode}: {tail}")


def check_dry(*, assertion: Assertion) -> Outcome:
    """Validate an assertion without an answer to check it against, for a dry run.

    Args:
        assertion: The assertion to validate.

    Returns:
        A pass, or a fail when a `matches` pattern is not a valid regex.

    Example:
        >>> check_dry(assertion=Assertion(kind=AssertionKind.MATCHES, value="(")).passed
        False
        >>> check_dry(assertion=Assertion(kind=AssertionKind.CONTAINS, value="x")).passed
        True
    """
    if assertion.kind is AssertionKind.MATCHES:
        try:
            re.compile(pattern=assertion.value)
        except re.error as error:
            return Outcome(assertion=assertion, passed=False, detail=f"invalid regex: {error}")
    return Outcome(assertion=assertion, passed=True)
