"""Runs the Claude Code CLI headless, as the agent under test."""

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .cost import Usage, usage_from_reply
from .logs import get_logger

log = get_logger(name=__name__)

# Loading only the project's settings keeps the user's own skills, plugins and hooks out of the run,
# so the skill under test is the only custom skill the agent sees.
_ISOLATION_ARGS: tuple[str, ...] = (
    "--setting-sources",
    "project",
    "--no-session-persistence",
    "--permission-mode",
    "dontAsk",
)


class AgentError(RuntimeError):
    """The agent run failed: the CLI crashed, timed out or answered something unreadable."""


@dataclass(frozen=True)
class AgentRun:
    """What one agent run produced.

    Attributes:
        output: The agent's final answer.
        cost_usd: What the run cost, as the CLI reports it.
        usage: The tokens the run used.
    """

    output: str
    cost_usd: float
    usage: Usage = field(default_factory=Usage)


def run_agent(
    *,
    prompt: str,
    cwd: Path,
    model: str,
    tools: tuple[str, ...],
    timeout_s: int,
    executable: str = "claude",
) -> AgentRun:
    """Ask the agent one question in a folder and wait for its final answer.

    Args:
        prompt: What the agent is asked. It goes in through stdin.
        cwd: The folder the agent works in, which holds the skill under test.
        model: The model to run.
        tools: The only tools the agent may use, and all of them run without asking.
        timeout_s: How long to wait before giving up.
        executable: The Claude Code CLI to run.

    Returns:
        The final answer and the cost.

    Raises:
        AgentError: If the CLI fails, times out or returns output that is not the expected JSON.
    """
    command = [
        executable,
        "--print",
        "--output-format",
        "json",
        "--model",
        model,
        *_ISOLATION_ARGS,
        "--tools",
        ",".join(tools),
    ]
    if tools:
        command += ["--allowedTools", ",".join(tools)]

    log.debug(
        "claude started", model=model, cwd=str(cwd), tools=list(tools), timeout_s=timeout_s, prompt_chars=len(prompt)
    )
    try:
        completed = subprocess.run(
            args=command,
            input=prompt,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise AgentError(f"the agent did not finish in {timeout_s}s") from error
    except FileNotFoundError as error:
        raise AgentError(f"cannot run {executable!r}: is Claude Code installed?") from error

    try:
        reply = json.loads(s=completed.stdout)
    except json.JSONDecodeError as error:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise AgentError(f"exit {completed.returncode}, unreadable output: {detail[:300]}") from error

    if completed.returncode != 0 or reply.get("is_error"):
        raise AgentError(f"exit {completed.returncode}: {reply.get('result', '')[:300]}")

    return AgentRun(
        output=reply.get("result", ""),
        cost_usd=float(reply.get("total_cost_usd", 0.0)),
        usage=usage_from_reply(reply=reply),
    )
