"""Shared fixtures: a throwaway repo with one skill and one case."""

from pathlib import Path

import pytest

CASE_TOML = """prompt = "Say hi"

[[assertions]]
type = "contains"
value = "hi"
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repo root holding skills/demo with a SKILL.md, a script, and one case in its tests/."""
    skill = tmp_path / "skills" / "demo"
    (skill / "tests" / "cases").mkdir(parents=True)
    (skill / "SKILL.md").write_text(data="---\nname: demo\n---\n", encoding="utf-8")
    (skill / "tests" / "cases" / "greet.toml").write_text(data=CASE_TOML, encoding="utf-8")
    return tmp_path
