"""Tests for the hashes and the git state."""

import subprocess
from pathlib import Path

from .provenance import git_state, hash_file, hash_skill


def test_the_skill_hash_ignores_tests_and_changes_with_the_skill(tmp_path: Path) -> None:
    (tmp_path / "SKILL.md").write_text(data="a", encoding="utf-8")
    before = hash_skill(skill_dir=tmp_path)

    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "case.toml").write_text(data="b", encoding="utf-8")
    assert hash_skill(skill_dir=tmp_path) == before

    (tmp_path / "references").mkdir()
    (tmp_path / "references" / "x.md").write_text(data="c", encoding="utf-8")
    assert hash_skill(skill_dir=tmp_path) != before


def test_the_file_hash_follows_the_content(tmp_path: Path) -> None:
    file = tmp_path / "case.toml"
    file.write_text(data="a", encoding="utf-8")
    first = hash_file(path=file)

    file.write_text(data="b", encoding="utf-8")

    assert hash_file(path=file) != first


def test_git_state_reports_the_commit_and_whether_it_is_dirty(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(
            args=["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
            cwd=tmp_path,
            check=True,
            capture_output=True,
        )

    git("init", "-q")
    (tmp_path / "f").write_text(data="1", encoding="utf-8")
    git("add", "f")
    git("commit", "-q", "-m", "x")

    commit, dirty = git_state(root=tmp_path)
    assert (len(commit), dirty) == (40, False)

    (tmp_path / "f").write_text(data="2", encoding="utf-8")
    assert git_state(root=tmp_path)[1] is True


def test_git_state_without_a_repo_is_unknown(tmp_path: Path) -> None:
    assert git_state(root=tmp_path / "missing") == ("unknown", True)
