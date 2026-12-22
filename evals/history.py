"""Stores every eval run in Postgres, so results can be compared across skill edits, models and time."""

from pathlib import Path
from typing import Any

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

from .logs import get_logger
from .rates import Rate
from .runner import CaseResult

log = get_logger(name=__name__)

_SCHEMA: Path = Path(__file__).with_name("schema.sql")


class HistoryError(RuntimeError):
    """The history database could not be reached or written."""


def connect(*, url: str) -> psycopg.Connection:
    """Open the history database and make sure its tables exist.

    Args:
        url: The Postgres connection string.

    Returns:
        A connection that commits each statement as it runs, so a crash keeps what was already stored.

    Raises:
        HistoryError: If the database cannot be reached or the schema cannot be applied.
    """
    try:
        connection = psycopg.connect(url, autocommit=True, connect_timeout=10)
        connection.execute(_SCHEMA.read_bytes())
    except psycopg.Error as error:
        raise HistoryError(f"cannot open the history database: {error}") from error
    return connection


def start_run(
    *,
    connection: psycopg.Connection,
    git_commit: str,
    git_dirty: bool,
    model: str,
    judge_model: str,
    repeats: int,
    rate: Rate | None,
) -> str:
    """Store the start of a run.

    Args:
        connection: The history database.
        git_commit: The commit the repo is at.
        git_dirty: Whether tracked files have uncommitted changes.
        model: The model that plays the agent.
        judge_model: The model that grades `judge` assertions.
        repeats: How many times each case runs.
        rate: The exchange rate used for the rupees, or None.

    Returns:
        The id of the run, which the results of its cases refer to.

    Raises:
        HistoryError: If the row cannot be written.
    """
    try:
        row = connection.execute(
            "insert into eval_run (git_commit, git_dirty, model, judge_model, repeats, usd_inr, rate_date)"
            " values (%s, %s, %s, %s, %s, %s, %s) returning id",
            (
                git_commit,
                git_dirty,
                model,
                judge_model,
                repeats,
                rate.usd_inr if rate else None,
                rate.as_of or None if rate else None,
            ),
        ).fetchone()
    except psycopg.Error as error:
        raise HistoryError(f"cannot store the run: {error}") from error
    if row is None:
        raise HistoryError("cannot store the run: the database returned no id")
    return str(row[0])


def result_values(*, result: CaseResult, rate: Rate | None, skill_hash: str, case_hash: str) -> dict[str, Any]:
    """Turn one run of a case into the column values of its `case_run` row.

    The answer is kept only for a run that failed, since that is when it is read.

    Args:
        result: The finished run of a case.
        rate: The exchange rate for the rupees, or None.
        skill_hash: The hash of the skill as it was tested.
        case_hash: The hash of the case file.

    Returns:
        The values by column name, without the run id.

    Example:
        >>> from .case import Case
        >>> from .cost import Usage
        >>> case = Case(skill="s", name="c", prompt="p", assertions=(), source=Path("c.toml"))
        >>> result = CaseResult(
        ...     case=case, outcomes=(), error="", output="hi", workspace=Path("w"), cost_usd=0.5, duration_s=2.0,
        ...     usage=Usage(input_tokens=3, output_tokens=4),
        ... )
        >>> values = result_values(result=result, rate=None, skill_hash="a", case_hash="b")
        >>> (values["passed"], values["answer"], values["input_tokens"], values["cost_inr"])
        (True, None, 3, None)
    """
    return {
        "skill": result.case.skill,
        "skill_hash": skill_hash,
        "case_name": result.case.name,
        "case_hash": case_hash,
        "repeat": result.repeat,
        "passed": result.passed,
        "error": result.error,
        "answer": None if result.passed else result.output,
        "input_tokens": result.usage.input_tokens,
        "cache_write_tokens": result.usage.cache_creation_tokens,
        "cache_read_tokens": result.usage.cache_read_tokens,
        "output_tokens": result.usage.output_tokens,
        "cost_usd": result.cost_usd,
        "cost_inr": result.cost_usd * rate.usd_inr if rate else None,
        "duration_s": result.duration_s,
        "detail": {
            "assertions": [
                {
                    "type": outcome.assertion.kind.value,
                    "value": outcome.assertion.value,
                    "path": outcome.assertion.path,
                    "passed": outcome.passed,
                    "detail": outcome.detail,
                }
                for outcome in result.outcomes
            ],
            "tools_used": list(result.tools_used),
            "skills_loaded": list(result.skills_loaded),
        },
    }


def record_result(
    *,
    connection: psycopg.Connection,
    run_id: str,
    result: CaseResult,
    rate: Rate | None,
    skill_hash: str,
    case_hash: str,
) -> None:
    """Store one finished run of a case under its run.

    Args:
        connection: The history database.
        run_id: The id that `start_run` returned.
        result: The finished run of a case.
        rate: The exchange rate for the rupees, or None.
        skill_hash: The hash of the skill as it was tested.
        case_hash: The hash of the case file.

    Raises:
        HistoryError: If the row cannot be written.
    """
    values = result_values(result=result, rate=rate, skill_hash=skill_hash, case_hash=case_hash)
    values["detail"] = Jsonb(values["detail"])
    names = ["run_id", *values]
    statement = sql.SQL("insert into case_run ({}) values ({})").format(
        sql.SQL(", ").join(sql.Identifier(name) for name in names),
        sql.SQL(", ").join(sql.Placeholder(name) for name in names),
    )
    try:
        connection.execute(statement, {"run_id": run_id, **values})
    except psycopg.Error as error:
        raise HistoryError(f"cannot store {result.case.skill}/{result.case.name}: {error}") from error
