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
        tools_used: The names of the tools the agent called, in order.
        skills_loaded: The skills the agent loaded, in order.
    """

    output: str
    cost_usd: float
    usage: Usage = field(default_factory=Usage)
    tools_used: tuple[str, ...] = ()
    skills_loaded: tuple[str, ...] = ()


@dataclass(frozen=True)
class Stream:
    """What one run's event stream held.

    Attributes:
        reply: The final `result` event, empty if the stream had none.
        tools_used: The names of the tools the agent called, in order.
        skills_loaded: The skills the agent loaded, in order.
    """

    reply: dict
    tools_used: tuple[str, ...]
    skills_loaded: tuple[str, ...]


def read_stream(*, stdout: str) -> Stream:
    r"""Read the `stream-json` output of a run: the final result and the tools the agent called.

    Lines that are not JSON are skipped. Calls made by a subagent are left out, since only the
    agent under test counts.

    Args:
        stdout: The CLI's standard output, one JSON event per line.

    Returns:
        The final result event and the tool and skill names in call order.

    Example:
        >>> call = '{"type": "tool_use", "name": "Skill", "input": {"skill": "s"}}'
        >>> lines = [
        ...     '{"type": "assistant", "message": {"content": [' + call + "]}}",
        ...     '{"type": "result", "result": "done"}',
        ... ]
        >>> stream = read_stream(stdout="\n".join(lines))
        >>> (stream.reply["result"], stream.tools_used, stream.skills_loaded)
        ('done', ('Skill',), ('s',))
    """
    reply: dict = {}
    tools: list[str] = []
    skills: list[str] = []
    for line in stdout.splitlines():
        try:
            event = json.loads(s=line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "result":
            reply = event
        elif event.get("type") == "assistant" and event.get("parent_tool_use_id") is None:
            for block in event.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                tools.append(block["name"])
                if block["name"] == "Skill":
                    skills.append(block.get("input", {}).get("skill", ""))
    return Stream(reply=reply, tools_used=tuple(tools), skills_loaded=tuple(skills))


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
        The final answer, the cost, and the tools and skills the agent called.

    Raises:
        AgentError: If the CLI fails, times out or ends without a result event.
    """
    command = [
        executable,
        "--print",
        "--output-format",
        "stream-json",
        "--verbose",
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

    stream = read_stream(stdout=completed.stdout)
    reply = stream.reply
    if not reply:
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise AgentError(f"exit {completed.returncode}, unreadable output: {detail[:300]}")

    if completed.returncode != 0 or reply.get("is_error"):
        raise AgentError(f"exit {completed.returncode}: {reply.get('result', '')[:300]}")

    return AgentRun(
        output=reply.get("result", ""),
        cost_usd=float(reply.get("total_cost_usd", 0.0)),
        usage=usage_from_reply(reply=reply),
        tools_used=stream.tools_used,
        skills_loaded=stream.skills_loaded,
    )
