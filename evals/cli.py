"""The `python -m evals` command: pick cases, run them and print the report."""

import os
import sys
from pathlib import Path
from typing import Annotated

import typer

from .discover import find_cases
from .history import HistoryError, connect, record_result, start_run
from .logs import LogLevel, get_logger, setup_logging
from .provenance import git_state, hash_file, hash_skill
from .rates import Rate, RateError, fetch_usd_inr
from .report import all_cases_passed, format_result, format_summary, save_results
from .runner import CaseResult, new_run_dir, run_cases
from .static import check_size

DEFAULT_MODEL: str = "claude-sonnet-5-5"

REPO_ROOT: Path = Path(__file__).resolve().parent.parent

# The local Postgres that `task db-start` runs, on a Unix socket in the repo's .tmp.
DEFAULT_DATABASE_URL: str = f"postgresql://evals@/evals?host={REPO_ROOT}/.tmp/postgres/sock"

# The agent's answers vary, so each case runs this many times unless told otherwise.
DEFAULT_REPEATS: int = 3

log = get_logger(name=__name__)

app = typer.Typer(add_completion=False, help="Run agent evals against the skills.")


def _use_color() -> bool:
    """Say whether log lines are coloured: on a terminal unless `NO_COLOR` is set, or whenever `FORCE_COLOR` is set."""
    if "FORCE_COLOR" in os.environ:
        return True
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _fail(*, message: str) -> typer.Exit:
    """Print an error to standard error and return the exit that stops the command with code 2."""
    typer.echo(f"error: {message}", err=True)
    return typer.Exit(code=2)


def _check_sizes(*, skills: list[str]) -> bool:
    """Check the size of each skill, print a line per skill, and say whether all of them fit."""
    fits = True
    for name in skills:
        problems = check_size(skill_dir=REPO_ROOT / "skills" / name)
        typer.echo(f"{'FAIL' if problems else 'PASS'}  {name}/size")
        for problem in problems:
            typer.echo(f"      {problem}")
        fits = fits and not problems
    return fits


def _resolve_rate(*, usd_inr: float | None, dry_run: bool) -> Rate | None:
    """Pick the rate for the rupees: the one given, none for a dry run (it costs nothing), or today's.

    Raises:
        typer.Exit: With code 2 if the rate has to be fetched and cannot be.
    """
    if usd_inr is not None:
        return Rate(usd_inr=usd_inr, as_of="", source="--usd-inr")
    if dry_run:
        return None
    try:
        return fetch_usd_inr()
    except RateError as error:
        raise _fail(message=f"{error}. Pass --usd-inr to set the rate yourself.") from error


@app.command()
def main(
    skill: Annotated[str | None, typer.Option(help="Run only the cases of this skill.")] = None,
    case: Annotated[str | None, typer.Option(help="Run only the cases with this name.")] = None,
    model: Annotated[str, typer.Option(help="The model that plays the agent.")] = DEFAULT_MODEL,
    judge_model: Annotated[
        str | None, typer.Option(help="The model that grades judge assertions. Default: --model.")
    ] = None,
    jobs: Annotated[int, typer.Option(min=1, help="How many runs go at once.")] = 1,
    repeat: Annotated[
        int,
        typer.Option(min=1, help="How many times each case runs. A case passes when more than half of its runs do."),
    ] = DEFAULT_REPEATS,
    list_cases: Annotated[bool, typer.Option("--list", help="List the cases and exit.")] = False,
    dry_run: Annotated[
        bool,
        typer.Option(
            help="Build the workspaces and validate the assertions without calling the agent or the judge, at no cost."
        ),
    ] = False,
    database_url: Annotated[
        str,
        typer.Option(
            envvar="DATABASE_URL",
            help="The Postgres that stores the history. Default: the local one that `task db-start` runs.",
        ),
    ] = DEFAULT_DATABASE_URL,
    no_record: Annotated[
        bool, typer.Option("--no-record", help="Do not store this run in the history database.")
    ] = False,
    usd_inr: Annotated[
        float | None,
        typer.Option(
            min=0.01,
            envvar="USD_INR",
            help="Rupees per US dollar, for the cost in INR. Default: fetched when the run starts.",
        ),
    ] = None,
    log_level: Annotated[
        LogLevel,
        typer.Option("--log", envvar="LOG_LEVEL", case_sensitive=False, help="The lowest level of log line to print."),
    ] = LogLevel.INFO,
) -> None:
    """Run the eval cases of the skills against a live agent, or list them.

    Stores every run in the history database unless --dry-run or --no-record is given. Checks the
    size of each skill first. Exits 0 when every skill fits and every case passed, 1 when one did
    not and 2 for a bad request. A dry run runs each case once, since nothing varies.
    """
    try:
        setup_logging(level=log_level, log_format=os.environ.get("LOG_FORMAT", "text"), color=_use_color())
    except ValueError as error:
        raise _fail(message=str(error)) from error

    try:
        cases = find_cases(root=REPO_ROOT, skill=skill, case=case)
    except ValueError as error:
        raise _fail(message=str(error)) from error

    if not cases:
        raise _fail(message="no cases match")

    if list_cases:
        typer.echo("\n".join(f"{item.skill}/{item.name}" for item in cases))
        return

    rate = _resolve_rate(usd_inr=usd_inr, dry_run=dry_run)
    judge = judge_model or model
    repeats = 1 if dry_run else repeat
    skills = sorted({item.skill for item in cases})

    history = None
    if not (dry_run or no_record):
        try:
            history = connect(url=database_url)
        except HistoryError as error:
            raise _fail(message=f"{error}. Run `task db-start`, pass --database-url, or pass --no-record.") from error

    sizes_fit = _check_sizes(skills=skills)
    run_dir = new_run_dir(root=REPO_ROOT)
    log.info(
        "evals started",
        case_count=len(cases),
        model=model,
        judge_model=judge,
        dry_run=dry_run,
        jobs=jobs,
        repeats=repeats,
        usd_inr=rate.usd_inr if rate else None,
        log_level=log_level.value,
        run_dir=str(run_dir),
    )
    run_id = ""
    if history is not None:
        commit, dirty = git_state(root=REPO_ROOT)
        try:
            run_id = start_run(
                connection=history,
                git_commit=commit,
                git_dirty=dirty,
                model=model,
                judge_model=judge,
                repeats=repeats,
                rate=rate,
            )
        except HistoryError as error:
            raise _fail(message=str(error)) from error
        log.info("history run started", history_run=run_id, git_commit=commit, git_dirty=dirty)
    skill_hashes = {name: hash_skill(skill_dir=REPO_ROOT / "skills" / name) for name in skills}

    def done(*, result: CaseResult) -> None:
        """Print a finished run and store it, and keep going if the store fails."""
        typer.echo(format_result(result=result, rate=rate))
        if history is None:
            return
        try:
            record_result(
                connection=history,
                run_id=run_id,
                result=result,
                rate=rate,
                skill_hash=skill_hashes[result.case.skill],
                case_hash=hash_file(path=result.case.source),
            )
        except HistoryError as error:
            log.error("history write failed", error=str(error))

    results = run_cases(
        cases=cases,
        root=REPO_ROOT,
        run_dir=run_dir,
        model=model,
        judge_model=judge,
        jobs=jobs,
        on_done=done,
        dry_run=dry_run,
        repeats=repeats,
    )
    saved = save_results(results=results, run_dir=run_dir, rate=rate)

    typer.echo(format_summary(results=results, rate=rate))
    typer.echo(f"saved to {saved}")
    if history is not None:
        history.close()
        typer.echo(f"stored in the history as run {run_id}")
    if not (sizes_fit and all_cases_passed(results=results)):
        raise typer.Exit(code=1)
