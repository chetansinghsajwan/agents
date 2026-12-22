"""The eval case: what the agent is asked, which files it starts with and how its work is checked."""

import tomllib
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

# Tools every eval agent may use. Bash is left out on purpose: a case that needs it lists it itself.
DEFAULT_TOOLS: tuple[str, ...] = ("Skill", "Read", "Write", "Edit", "Glob", "Grep")

DEFAULT_TIMEOUT_S: int = 300


class AssertionKind(StrEnum):
    """The ways a case can check the agent's work."""

    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    MATCHES = "matches"
    FILE_EXISTS = "file_exists"
    FILE_CONTAINS = "file_contains"
    COMMAND = "command"
    JUDGE = "judge"
    SKILL_LOADED = "skill_loaded"
    SKILL_NOT_LOADED = "skill_not_loaded"
    TOOL_USED = "tool_used"
    TOOL_ORDER = "tool_order"


@dataclass(frozen=True)
class Assertion:
    """One check on the agent's final answer or on the files it left in the workspace.

    Attributes:
        kind: How to check.
        value: The text, regex, shell command, judge rubric, skill name, tool name or comma-separated
            tool names in order, depending on the kind. A skill kind defaults to the skill under test.
        path: The workspace file for the file kinds, empty for the others.
    """

    kind: AssertionKind
    value: str = ""
    path: str = ""


@dataclass(frozen=True)
class Fixture:
    """A file written into the workspace before the agent starts.

    Attributes:
        path: Where the file goes, relative to the workspace.
        content: What the file holds.
    """

    path: str
    content: str


@dataclass(frozen=True)
class Case:
    """One eval: a prompt for the agent and the assertions its work must pass.

    Attributes:
        skill: The skill under test, the name of its folder in skills/.
        name: The case name, the file name without the extension.
        prompt: What the agent is asked.
        assertions: The checks, all of which must pass.
        fixtures: The files the workspace starts with.
        tools: The tools the agent may use.
        timeout_s: How long the agent may run before the case fails.
        source: The case file, for error messages.
    """

    skill: str
    name: str
    prompt: str
    assertions: tuple[Assertion, ...]
    source: Path
    fixtures: tuple[Fixture, ...] = ()
    tools: tuple[str, ...] = DEFAULT_TOOLS
    timeout_s: int = DEFAULT_TIMEOUT_S


def load_case(*, skill: str, path: Path) -> Case:
    r"""Read a case file.

    Args:
        skill: The skill the case belongs to.
        path: The TOML case file.

    Returns:
        The parsed case, named after the file.

    Raises:
        ValueError: If the file is not valid TOML or breaks the case format.

    Example:
        >>> import tempfile
        >>> folder = Path(tempfile.mkdtemp())
        >>> file = folder / "greet.toml"
        >>> _ = file.write_text(
        ...     data='prompt = "Say hi"\n[[assertions]]\ntype = "contains"\nvalue = "hi"\n',
        ...     encoding="utf-8",
        ... )
        >>> load_case(skill="demo", path=file).assertions[0].kind
        <AssertionKind.CONTAINS: 'contains'>
    """
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path}: invalid TOML: {error}") from error

    prompt = raw.get("prompt", "")
    if not prompt:
        raise ValueError(f"{path}: `prompt` is required")

    assertions = tuple(_load_assertion(path=path, skill=skill, raw=item) for item in raw.get("assertions", []))
    if not assertions:
        raise ValueError(f"{path}: at least one [[assertions]] entry is required")

    fixtures = tuple(_load_fixture(path=path, raw=item) for item in raw.get("fixtures", []))

    return Case(
        skill=skill,
        name=path.stem,
        prompt=prompt,
        assertions=assertions,
        fixtures=fixtures,
        tools=tuple(raw.get("tools", DEFAULT_TOOLS)),
        timeout_s=raw.get("timeout_s", DEFAULT_TIMEOUT_S),
        source=path,
    )


def _load_assertion(*, path: Path, skill: str, raw: dict) -> Assertion:
    """Turn one `[[assertions]]` table into an assertion, checking its fields fit its kind."""
    try:
        kind = AssertionKind(raw.get("type"))
    except ValueError as error:
        kinds = ", ".join(kind.value for kind in AssertionKind)
        raise ValueError(f"{path}: unknown assertion type {raw.get('type')!r}, use one of {kinds}") from error

    value = raw.get("value", "")
    if kind in (AssertionKind.SKILL_LOADED, AssertionKind.SKILL_NOT_LOADED):
        value = value or skill
    file_path = raw.get("path", "")

    if kind is AssertionKind.FILE_EXISTS and not file_path:
        raise ValueError(f"{path}: `file_exists` needs `path`")
    if kind is AssertionKind.FILE_CONTAINS and not (file_path and value):
        raise ValueError(f"{path}: `file_contains` needs `path` and `value`")
    if kind not in (AssertionKind.FILE_EXISTS, AssertionKind.FILE_CONTAINS) and not value:
        raise ValueError(f"{path}: `{kind.value}` needs `value`")

    return Assertion(kind=kind, value=value, path=file_path)


def _load_fixture(*, path: Path, raw: dict) -> Fixture:
    """Turn one `[[fixtures]]` table into a fixture."""
    if "path" not in raw or "content" not in raw:
        raise ValueError(f"{path}: a fixture needs `path` and `content`")
    return Fixture(path=raw["path"], content=raw["content"])
