"""Tests for the skill size check."""

from pathlib import Path

from .static import Limits, check_size


def skill(*, folder: Path, text: str) -> Path:
    """Write a SKILL.md in the folder and return the folder."""
    (folder / "SKILL.md").write_text(data=text, encoding="utf-8")
    return folder


def test_a_small_skill_fits(tmp_path: Path) -> None:
    folder = skill(folder=tmp_path, text="---\nname: demo\ndescription: Does a thing.\n---\nBody\n")

    assert check_size(skill_dir=folder) == []


def test_reports_each_limit_that_is_broken(tmp_path: Path) -> None:
    folder = skill(folder=tmp_path, text="---\nname: demo\ndescription: Does a thing.\n---\n" + "line\n" * 10)

    problems = check_size(
        skill_dir=folder, limits=Limits(name_chars=3, description_chars=5, body_lines=5, body_tokens=1)
    )

    assert problems == [
        "name is 4 characters, over the 3 limit",
        "description is 13 characters, over the 5 limit",
        "SKILL.md is 14 lines, over the 5 limit",
        "SKILL.md is about 24 tokens, over the 1 limit",
    ]


def test_reads_a_folded_description(tmp_path: Path) -> None:
    folder = skill(folder=tmp_path, text="---\nname: demo\ndescription: >\n  one\n  two\n---\n")

    assert check_size(skill_dir=folder, limits=Limits(description_chars=6)) == [
        "description is 7 characters, over the 6 limit"
    ]


def test_a_missing_file_or_field_is_a_problem(tmp_path: Path) -> None:
    assert check_size(skill_dir=tmp_path) == ["no SKILL.md"]

    folder = skill(folder=tmp_path, text="no frontmatter\n")
    assert check_size(skill_dir=folder) == ["name is missing", "description is missing"]


def test_every_skill_in_the_repo_fits() -> None:
    root = Path(__file__).resolve().parent.parent / "skills"

    assert {folder.name: check_size(skill_dir=folder) for folder in root.iterdir() if folder.is_dir()} == {
        folder.name: [] for folder in root.iterdir() if folder.is_dir()
    }
