"""Runs eval cases: builds a workspace, asks the agent, then checks its work."""

import itertools
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path

from .agent import AgentError, AgentRun, run_agent
from .case import Case
from .checks import Outcome, check, check_dry
from .cost import Usage
from .judge import Verdict, judge_answer
from .logs import CASE, get_logger, progress_prefix
from .workspace import build_workspace

log = get_logger(name=__name__)

# Runs the agent, called as `agent(prompt=..., cwd=..., model=..., tools=..., timeout_s=...)`.
Agent = Callable[..., AgentRun]


@dataclass(frozen=True)
class CaseResult:
    """How one case went.

    Attributes:
        case: The case that ran.
        outcomes: The result of each assertion, empty if the agent failed.
        error: Why the agent run failed, empty when it ran.
        output: The agent's final answer, empty if the agent failed.
        workspace: The folder the agent worked in, kept for inspection.
        cost_usd: The agent's cost plus the judges'.
        usage: The tokens the agent and the judges used.
        duration_s: How long the case took.
        dry_run: Whether the agent was skipped, so the assertions were only validated.
        repeat: Which run of the case this is, counting from 1.
        repeats: How many times the case runs.
        tools_used: The names of the tools the agent called, in order.
        skills_loaded: The skills the agent loaded, in order.
    """

    case: Case
    outcomes: tuple[Outcome, ...]
    error: str
    output: str
    workspace: Path
    cost_usd: float
    duration_s: float
    usage: Usage = field(default_factory=Usage)
    dry_run: bool = False
    repeat: int = 1
    repeats: int = 1
    tools_used: tuple[str, ...] = ()
    skills_loaded: tuple[str, ...] = ()

    @property
    def passed(self) -> bool:
        """Whether the agent ran and every assertion held."""
        return not self.error and all(outcome.passed for outcome in self.outcomes)


def run_case(
    *,
    case: Case,
    root: Path,
    run_dir: Path,
    model: str,
    judge_model: str,
    agent: Agent = run_agent,
    position: int = 1,
    total: int = 1,
    dry_run: bool = False,
    repeat: int = 1,
    repeats: int = 1,
) -> CaseResult:
    """Run one case in a fresh workspace under the run folder.

    Args:
        case: The case to run.
        root: The repo root, which holds the skills/ folder.
        run_dir: The folder of this run. The case works in a subfolder of it.
        model: The model that plays the agent.
        judge_model: The model that grades `judge` assertions.
        agent: Runs the agent. Replaced in tests.
        position: Where this case starts in the run, counting from 1, for the progress line.
        total: How many cases the run has.
        dry_run: Skip the agent and the judge, and only validate the assertions. Costs nothing.
        repeat: Which run of the case this is, counting from 1. Each run gets its own workspace.
        repeats: How many times the case runs.

    Returns:
        The result. An agent failure is recorded in `error`, not raised, so other cases still run.
    """
    token = CASE.set(f"{case.skill}/{case.name}")
    try:
        return _run_case(
            case=case,
            root=root,
            run_dir=run_dir,
            model=model,
            judge_model=judge_model,
            agent=agent,
            progress=progress_prefix(position=position, total=total),
            dry_run=dry_run,
            repeat=repeat,
            repeats=repeats,
        )
    finally:
        CASE.reset(token)


def _run_case(
    *,
    case: Case,
    root: Path,
    run_dir: Path,
    model: str,
    judge_model: str,
    agent: Agent,
    progress: str,
    dry_run: bool,
    repeat: int,
    repeats: int,
) -> CaseResult:
    """Run one case with its name in the log context. Each step is logged before it runs."""
    started = time.monotonic()
    workspace = run_dir / case.skill / case.name / f"run-{repeat}"

    log.info(
        f"{progress} case started",
        tools=list(case.tools),
        timeout_s=case.timeout_s,
        assertion_count=len(case.assertions),
        repeat=repeat,
        repeats=repeats,
    )
    build_workspace(root=root, case=case, workspace=workspace)
    log.debug("workspace built", workspace=str(workspace), fixture_count=len(case.fixtures))

    if dry_run:
        log.info("agent skipped", reason="dry run")
        run = AgentRun(output="", cost_usd=0.0)
    else:
        log.info("agent started", model=model)
        try:
            run = agent(
                prompt=case.prompt,
                cwd=workspace,
                model=model,
                tools=case.tools,
                timeout_s=case.timeout_s,
            )
        except AgentError as error:
            log.error("agent failed", error=str(error), error_type=type(error).__name__)
            return CaseResult(
                case=case,
                outcomes=(),
                error=str(error),
                output="",
                workspace=workspace,
                cost_usd=0.0,
                duration_s=time.monotonic() - started,
                repeat=repeat,
                repeats=repeats,
            )

    def judge(*, rubric: str) -> Verdict:
        """Grade the answer of this case against a rubric."""
        return judge_answer(rubric=rubric, task=case.prompt, answer=run.output, model=judge_model)

    outcomes: list[Outcome] = []
    for index, assertion in enumerate(case.assertions, start=1):
        log.debug(
            "assertion started",
            index=index,
            assertion_count=len(case.assertions),
            kind=assertion.kind.value,
        )
        if dry_run:
            outcomes.append(check_dry(assertion=assertion))
            continue
        try:
            outcomes.append(check(assertion=assertion, run=run, workspace=workspace, judge=judge))
        except AgentError as error:
            log.warn("judge failed", error=str(error), error_type=type(error).__name__)
            outcomes.append(Outcome(assertion=assertion, passed=False, detail=f"judge failed: {error}"))

    return CaseResult(
        case=case,
        outcomes=tuple(outcomes),
        error="",
        output=run.output,
        workspace=workspace,
        cost_usd=run.cost_usd + sum(outcome.cost_usd for outcome in outcomes),
        usage=sum((outcome.usage for outcome in outcomes), start=run.usage),
        duration_s=time.monotonic() - started,
        dry_run=dry_run,
        repeat=repeat,
        repeats=repeats,
        tools_used=run.tools_used,
        skills_loaded=run.skills_loaded,
    )


def run_cases(
    *,
    cases: list[Case],
    root: Path,
    run_dir: Path,
    model: str,
    judge_model: str,
    jobs: int,
    agent: Agent = run_agent,
    on_done: Callable[..., None] | None = None,
    dry_run: bool = False,
    repeats: int = 1,
) -> list[CaseResult]:
    """Run many cases, each `repeats` times, up to `jobs` runs at once.

    Args:
        cases: The cases to run.
        root: The repo root, which holds the skills/ folder.
        run_dir: The folder of this run.
        model: The model that plays the agent.
        judge_model: The model that grades `judge` assertions.
        jobs: How many cases run at the same time.
        agent: Runs the agent. Replaced in tests.
        on_done: Called as `on_done(result=...)` the moment a case finishes, for live progress.
        dry_run: Skip the agent and the judge, and only validate the assertions. Costs nothing.
        repeats: How many times each case runs, since the agent's answers vary from run to run.

    Returns:
        One result per run, grouped by case in the order of `cases`.
    """
    # Numbers the cases in the order they actually start, which is not the list order when jobs > 1.
    # `next` on a count is atomic in CPython, so the workers need no lock.
    starts = itertools.count(start=1)

    runs = [(case, repeat) for case in cases for repeat in range(1, repeats + 1)]

    def start(*, case: Case, repeat: int) -> CaseResult:
        """Run one run of a case under the next start number."""
        return run_case(
            case=case,
            root=root,
            run_dir=run_dir,
            model=model,
            judge_model=judge_model,
            agent=agent,
            position=next(starts),
            total=len(runs),
            dry_run=dry_run,
            repeat=repeat,
            repeats=repeats,
        )

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(start, case=case, repeat=repeat) for case, repeat in runs]
        if on_done is not None:
            for future in as_completed(futures):
                on_done(result=future.result())
        return [future.result() for future in futures]


def new_run_dir(*, root: Path) -> Path:
    r"""Pick the folder for a new run, named by the time it starts.

    Args:
        root: The repo root. Runs live in its `.tmp/evals/`, which git ignores.

    Returns:
        The folder path, not created yet.

    Example:
        >>> import re
        >>> bool(re.fullmatch(pattern=r"\d{8}-\d{6}", string=new_run_dir(root=Path("/r")).name))
        True
    """
    return root / ".tmp" / "evals" / time.strftime("%Y%m%d-%H%M%S")
