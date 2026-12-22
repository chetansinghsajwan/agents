"""Checks on a skill's files that need no agent: the sizes that keep it cheap to load and valid for every tool."""

import re
from dataclasses import dataclass
from pathlib import Path

# The limits that hold across the tools. The agentskills.io spec sets the name and description caps and
# recommends the body size, and the Claude Code, Antigravity and Anthropic guides repeat it.
MAX_NAME_CHARS: int = 64
MAX_DESCRIPTION_CHARS: int = 1024
MAX_BODY_LINES: int = 500
MAX_BODY_TOKENS: int = 5000

# No tokenizer is installed, so the tokens are estimated at one per four characters.
_CHARS_PER_TOKEN: int = 4


@dataclass(frozen=True)
class Limits:
    """The size limits one skill is held to.

    Attributes:
        name_chars: The most characters in the name.
        description_chars: The most characters in the description.
        body_lines: The most lines in SKILL.md.
        body_tokens: The most estimated tokens in SKILL.md.
    """

    name_chars: int = MAX_NAME_CHARS
    description_chars: int = MAX_DESCRIPTION_CHARS
    body_lines: int = MAX_BODY_LINES
    body_tokens: int = MAX_BODY_TOKENS


def check_size(*, skill_dir: Path, limits: Limits = Limits()) -> list[str]:  # noqa: B008
    r"""Check a skill's name, description and SKILL.md against the size limits.

    Args:
        skill_dir: The skill folder, which holds SKILL.md.
        limits: The limits to hold it to.

    Returns:
        One message per problem, empty when the skill fits.

    Example:
        >>> import tempfile
        >>> folder = Path(tempfile.mkdtemp())
        >>> text = "---\nname: x\ndescription: " + "d" * 2000 + "\n---\n"
        >>> _ = (folder / "SKILL.md").write_text(data=text, encoding="utf-8")
        >>> check_size(skill_dir=folder)
        ['description is 2000 characters, over the 1024 limit']
    """
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return ["no SKILL.md"]
    text = skill_file.read_text(encoding="utf-8")

    problems: list[str] = []
    name = _field(text=text, key="name")
    description = _field(text=text, key="description")
    if not name:
        problems.append("name is missing")
    elif len(name) > limits.name_chars:
        problems.append(f"name is {len(name)} characters, over the {limits.name_chars} limit")
    if not description:
        problems.append("description is missing")
    elif len(description) > limits.description_chars:
        problems.append(f"description is {len(description)} characters, over the {limits.description_chars} limit")

    lines = len(text.splitlines())
    if lines > limits.body_lines:
        problems.append(f"SKILL.md is {lines} lines, over the {limits.body_lines} limit")
    tokens = len(text) // _CHARS_PER_TOKEN
    if tokens > limits.body_tokens:
        problems.append(f"SKILL.md is about {tokens} tokens, over the {limits.body_tokens} limit")
    return problems


def _field(*, text: str, key: str) -> str:
    """Read one top-level field of the frontmatter, joining a folded or quoted value onto one line."""
    front = re.match(pattern=r"---\n(.*?)\n---", string=text, flags=re.DOTALL)
    if front is None:
        return ""
    found = re.search(pattern=rf"^{key}:[ \t]*(.*(?:\n[ \t]+.*)*)", string=front.group(1), flags=re.MULTILINE)
    if found is None:
        return ""
    value = " ".join(part.strip() for part in found.group(1).splitlines())
    value = value.strip()
    if value[:1] in ("|", ">"):
        value = value[1:].strip()
    return value.strip("\"'")
