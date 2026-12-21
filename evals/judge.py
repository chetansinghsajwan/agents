"""Asks a model whether the agent's answer meets a rubric, for what a regex cannot check."""

import json
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .agent import run_agent
from .cost import Usage
from .logs import get_logger

log = get_logger(name=__name__)

_PROMPT: str = """You grade the work of an AI agent against a rubric.

Task given to the agent:
<task>
{task}
</task>

The agent's final answer:
<answer>
{answer}
</answer>

Rubric:
<rubric>
{rubric}
</rubric>

Judge only against the rubric. Reply with one JSON object and nothing else:
{{"pass": true or false, "reason": "one sentence"}}"""

_JUDGE_TIMEOUT_S: int = 120


@dataclass(frozen=True)
class Verdict:
    """The judge's decision.

    Attributes:
        passed: Whether the answer meets the rubric.
        reason: The judge's one-sentence reason.
        cost_usd: What the judging cost.
        usage: The tokens the judging used.
    """

    passed: bool
    reason: str
    cost_usd: float
    usage: Usage = field(default_factory=Usage)


def parse_verdict(*, text: str) -> tuple[bool, str]:
    r"""Read the pass flag and the reason out of the judge's reply.

    Args:
        text: The judge's reply, which may wrap the JSON in prose or a code fence.

    Returns:
        Whether it passed, and the reason.

    Raises:
        ValueError: If the reply holds no JSON object with a boolean `pass`.

    Example:
        >>> parse_verdict(text='```json\n{"pass": true, "reason": "ok"}\n```')
        (True, 'ok')
    """
    found = re.search(pattern=r"\{.*\}", string=text, flags=re.DOTALL)
    if found is None:
        raise ValueError(f"the judge did not reply with JSON: {text[:200]!r}")
    try:
        data = json.loads(s=found.group(0))
    except json.JSONDecodeError as error:
        raise ValueError(f"the judge's JSON is invalid: {text[:200]!r}") from error
    if not isinstance(data.get("pass"), bool):
        raise ValueError(f"the judge's JSON has no boolean `pass`: {text[:200]!r}")
    return data["pass"], str(data.get("reason", ""))


def judge_answer(*, rubric: str, task: str, answer: str, model: str) -> Verdict:
    """Grade an answer against a rubric with a model that has no tools.

    Args:
        rubric: What a passing answer must do.
        task: The prompt the agent was given.
        answer: The agent's final answer.
        model: The judge model.

    Returns:
        The verdict. A reply that is not valid JSON counts as a fail, with the problem as the reason.

    Raises:
        AgentError: If the judge run itself fails.
    """
    log.info("judge started", model=model, rubric_chars=len(rubric))
    with tempfile.TemporaryDirectory() as scratch:
        run = run_agent(
            prompt=_PROMPT.format(task=task, answer=answer, rubric=rubric),
            cwd=Path(scratch),
            model=model,
            tools=(),
            timeout_s=_JUDGE_TIMEOUT_S,
        )

    try:
        passed, reason = parse_verdict(text=run.output)
    except ValueError as error:
        return Verdict(passed=False, reason=str(error), cost_usd=run.cost_usd, usage=run.usage)
    return Verdict(passed=passed, reason=reason, cost_usd=run.cost_usd, usage=run.usage)
