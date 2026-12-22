"""Identifies what a run tested: the git commit, and a hash of the skill and of the case file."""

import hashlib
import subprocess
from pathlib import Path

from .workspace import NOT_INSTALLED


def hash_skill(*, skill_dir: Path) -> str:
    """Hash the files an agent would install for a skill, so an edit to the skill changes the hash.

    The tests are left out, since they are not part of the installed skill.

    Args:
        skill_dir: The skill folder.

    Returns:
        The hex SHA-256 of the file paths and contents, in path order.

    Example:
        >>> import tempfile
        >>> folder = Path(tempfile.mkdtemp())
        >>> _ = (folder / "SKILL.md").write_text(data="a", encoding="utf-8")
        >>> first = hash_skill(skill_dir=folder)
        >>> (folder / "tests").mkdir()
        >>> _ = (folder / "tests" / "x.toml").write_text(data="b", encoding="utf-8")
        >>> hash_skill(skill_dir=folder) == first
        True
        >>> _ = (folder / "SKILL.md").write_text(data="c", encoding="utf-8")
        >>> hash_skill(skill_dir=folder) == first
        False
    """
    digest = hashlib.sha256()
    for file in sorted(skill_dir.rglob("*")):
        relative = file.relative_to(skill_dir)
        if not file.is_file() or any(part in NOT_INSTALLED for part in relative.parts):
            continue
        digest.update(relative.as_posix().encode())
        digest.update(b"\0")
        digest.update(file.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def hash_file(*, path: Path) -> str:
    """Hash one file, for the case file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_state(*, root: Path) -> tuple[str, bool]:
    """Read the commit the repo is at, and whether tracked files have uncommitted changes.

    Args:
        root: The repo root.

    Returns:
        The commit hash and the dirty flag, or `unknown` and True when git cannot say.
    """
    try:
        commit = subprocess.run(
            args=["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True
        ).stdout.strip()
        changes = subprocess.run(
            args=["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown", True
    return commit, bool(changes)
