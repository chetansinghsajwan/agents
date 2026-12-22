"""Tests for storing runs. The row values need no database. One test uses the local Postgres when it is up."""

import os
from pathlib import Path

import pytest

from .case import Assertion, AssertionKind, Case
from .checks import Outcome
from .cli import DEFAULT_DATABASE_URL
from .cost import Usage
from .history import HistoryError, connect, record_result, result_values, start_run
from .rates import Rate
from .runner import CaseResult


def make_result(*, passed: bool) -> CaseResult:
    """A finished run with one assertion that passed or failed."""
    assertion = Assertion(kind=AssertionKind.SKILL_LOADED, value="demo")
    case = Case(skill="demo", name="greet", prompt="p", assertions=(assertion,), source=Path("greet.toml"))
    return CaseResult(
        case=case,
        outcomes=(Outcome(assertion=assertion, passed=passed, detail="" if passed else "not loaded"),),
        error="",
        output="the answer",
        workspace=Path("w"),
        cost_usd=0.5,
        duration_s=2.0,
        usage=Usage(input_tokens=1, cache_creation_tokens=2, cache_read_tokens=3, output_tokens=4),
        repeat=2,
        repeats=3,
        tools_used=("Skill",),
        skills_loaded=("demo",),
    )


def test_a_passed_run_keeps_no_answer_and_a_failed_run_keeps_it() -> None:
    passed = result_values(result=make_result(passed=True), rate=None, skill_hash="s", case_hash="c")
    failed = result_values(result=make_result(passed=False), rate=None, skill_hash="s", case_hash="c")

    assert passed["answer"] is None
    assert failed["answer"] == "the answer"


def test_the_values_carry_tokens_rupees_and_detail() -> None:
    rate = Rate(usd_inr=90.0, as_of="2026-12-22", source="test")

    values = result_values(result=make_result(passed=False), rate=rate, skill_hash="s", case_hash="c")

    assert (values["input_tokens"], values["cache_write_tokens"], values["cache_read_tokens"]) == (1, 2, 3)
    assert (values["output_tokens"], values["cost_usd"], values["cost_inr"], values["repeat"]) == (4, 0.5, 45.0, 2)
    assert values["detail"]["skills_loaded"] == ["demo"]
    assert values["detail"]["assertions"][0]["detail"] == "not loaded"


def test_an_unreachable_database_is_a_history_error() -> None:
    with pytest.raises(HistoryError, match="cannot open the history database"):
        connect(url="postgresql://nobody@/none?host=/nonexistent")


def test_stores_a_run_and_its_results() -> None:
    url = os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    try:
        connection = connect(url=url)
    except HistoryError:
        pytest.skip("no Postgres is running: start one with `task db-start`")

    with connection, connection.transaction(force_rollback=True):
        run_id = start_run(
            connection=connection,
            git_commit="abc",
            git_dirty=False,
            model="m",
            judge_model="j",
            repeats=3,
            rate=None,
        )
        record_result(
            connection=connection,
            run_id=run_id,
            result=make_result(passed=False),
            rate=None,
            skill_hash="s",
            case_hash="c",
        )
        [(skill, passed, answer, tools)] = connection.execute(
            "select skill, passed, answer, detail -> 'tools_used' from case_run where run_id = %s", (run_id,)
        ).fetchall()

    assert (skill, passed, answer, tools) == ("demo", False, "the answer", ["Skill"])
