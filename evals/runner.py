"""Runs eval cases: builds a workspace, asks the agent, then checks its work."""

import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .agent import AgentError, AgentRun, run_agent
from .case import Case
from .checks import Outcome, check
from .judge import Verdict, judge_answer
from .workspace import build_workspace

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
        duration_s: How long the case took.
    """

    case: Case
    outcomes: tuple[Outcome, ...]
    error: str
    output: str
    workspace: Path
    cost_usd: float
    duration_s: float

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
) -> CaseResult:
    """Run one case in a fresh workspace under the run folder.

    Args:
        case: The case to run.
        root: The repo root, which holds the skills/ folder.
        run_dir: The folder of this run. The case works in a subfolder of it.
        model: The model that plays the agent.
        judge_model: The model that grades `judge` assertions.
        agent: Runs the agent. Replaced in tests.

    Returns:
        The result. An agent failure is recorded in `error`, not raised, so other cases still run.
    """
    started = time.monotonic()
    workspace = run_dir / case.skill / case.name
    build_workspace(root=root, case=case, workspace=workspace)

    try:
        run = agent(
            prompt=case.prompt,
            cwd=workspace,
            model=model,
            tools=case.tools,
            timeout_s=case.timeout_s,
        )
    except AgentError as error:
        return CaseResult(
            case=case,
            outcomes=(),
            error=str(error),
            output="",
            workspace=workspace,
            cost_usd=0.0,
            duration_s=time.monotonic() - started,
        )

    def judge(*, rubric: str) -> Verdict:
        """Grade the answer of this case against a rubric."""
        return judge_answer(rubric=rubric, task=case.prompt, answer=run.output, model=judge_model)

    outcomes: list[Outcome] = []
    for assertion in case.assertions:
        try:
            outcomes.append(check(assertion=assertion, output=run.output, workspace=workspace, judge=judge))
        except AgentError as error:
            outcomes.append(Outcome(assertion=assertion, passed=False, detail=f"judge failed: {error}"))

    return CaseResult(
        case=case,
        outcomes=tuple(outcomes),
        error="",
        output=run.output,
        workspace=workspace,
        cost_usd=run.cost_usd + sum(outcome.cost_usd for outcome in outcomes),
        duration_s=time.monotonic() - started,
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
) -> list[CaseResult]:
    """Run many cases, up to `jobs` at once.

    Args:
        cases: The cases to run.
        root: The repo root, which holds the skills/ folder.
        run_dir: The folder of this run.
        model: The model that plays the agent.
        judge_model: The model that grades `judge` assertions.
        jobs: How many cases run at the same time.
        agent: Runs the agent. Replaced in tests.

    Returns:
        One result per case, in the order of `cases`.
    """
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [
            pool.submit(
                run_case,
                case=case,
                root=root,
                run_dir=run_dir,
                model=model,
                judge_model=judge_model,
                agent=agent,
            )
            for case in cases
        ]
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
