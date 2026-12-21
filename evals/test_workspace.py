"""Tests for building the agent's workspace."""

from pathlib import Path

import pytest

from .case import Case, Fixture
from .workspace import build_workspace


def make_case(*, repo: Path, fixtures: tuple[Fixture, ...] = ()) -> Case:
    """A demo case with the given fixtures."""
    return Case(skill="demo", name="greet", prompt="p", assertions=(), source=repo, fixtures=fixtures)


def test_installs_the_skill_without_its_tests(repo: Path) -> None:
    work = repo / "work"

    build_workspace(root=repo, case=make_case(repo=repo), workspace=work)

    installed = work / ".claude" / "skills" / "demo"
    assert (installed / "SKILL.md").is_file()
    assert not (installed / "tests").exists()


def test_writes_fixtures(repo: Path) -> None:
    work = repo / "work"
    case = make_case(repo=repo, fixtures=(Fixture(path="notes/a.txt", content="hello"),))

    build_workspace(root=repo, case=case, workspace=work)

    assert (work / "notes" / "a.txt").read_text(encoding="utf-8") == "hello"


def test_rejects_a_fixture_outside_the_workspace(repo: Path) -> None:
    case = make_case(repo=repo, fixtures=(Fixture(path="../escape.txt", content="x"),))

    with pytest.raises(ValueError, match="leaves the workspace"):
        build_workspace(root=repo, case=case, workspace=repo / "work")
