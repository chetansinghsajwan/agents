"""Builds the folder an agent works in, holding only the skill under test and the case's files."""

import shutil
from pathlib import Path

from .case import Case

# What an agent does not get when it installs a skill: the tests and the bytecode.
NOT_INSTALLED: tuple[str, ...] = ("tests", "__pycache__")


def build_workspace(*, root: Path, case: Case, workspace: Path) -> None:
    """Create the workspace of a case.

    The skill is copied without its tests, as an agent would install it, and the fixtures are
    written beside it.

    Args:
        root: The repo root, which holds the skills/ folder.
        case: The case to prepare.
        workspace: The folder to build. It must not exist yet.

    Raises:
        ValueError: If a fixture path would land outside the workspace.
        FileExistsError: If the workspace already exists.

    Example:
        >>> import tempfile
        >>> root = Path(tempfile.mkdtemp())
        >>> (root / "skills" / "demo").mkdir(parents=True)
        >>> _ = (root / "skills" / "demo" / "SKILL.md").write_text(data="x", encoding="utf-8")
        >>> case = Case(skill="demo", name="c", prompt="p", assertions=(), source=root)
        >>> build_workspace(root=root, case=case, workspace=root / "work")
        >>> (root / "work" / ".claude" / "skills" / "demo" / "SKILL.md").is_file()
        True
    """
    workspace.mkdir(parents=True, exist_ok=False)

    shutil.copytree(
        src=root / "skills" / case.skill,
        dst=workspace / ".claude" / "skills" / case.skill,
        ignore=shutil.ignore_patterns(*NOT_INSTALLED),
    )

    for fixture in case.fixtures:
        target = (workspace / fixture.path).resolve()
        if not target.is_relative_to(workspace.resolve()):
            raise ValueError(f"{case.source}: fixture path {fixture.path!r} leaves the workspace")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(data=fixture.content, encoding="utf-8")
