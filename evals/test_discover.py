"""Tests for finding cases in the skills."""

from pathlib import Path

import pytest

from .discover import find_cases


def test_finds_the_cases_of_every_skill(repo: Path) -> None:
    assert [(case.skill, case.name) for case in find_cases(root=repo)] == [("demo", "greet")]


def test_filters_by_case_name(repo: Path) -> None:
    assert find_cases(root=repo, case="other") == []


def test_rejects_an_unknown_skill(repo: Path) -> None:
    with pytest.raises(ValueError, match="no skill named 'nope'"):
        find_cases(root=repo, skill="nope")
