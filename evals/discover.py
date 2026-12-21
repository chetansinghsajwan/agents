"""Finds the eval cases inside the skills."""

from pathlib import Path

from .case import Case, load_case

# Where a skill keeps its cases, relative to the skill folder.
CASES_DIR: str = "tests/cases"


def find_cases(*, root: Path, skill: str | None = None, case: str | None = None) -> list[Case]:
    """Load the cases of every skill, or of one skill or one case.

    Args:
        root: The repo root, which holds the skills/ folder.
        skill: Keep only this skill's cases.
        case: Keep only the cases with this name.

    Returns:
        The cases, sorted by skill and then name.

    Raises:
        ValueError: If a case file is invalid, or `skill` names no skill.

    Example:
        >>> import tempfile
        >>> find_cases(root=Path(tempfile.mkdtemp()))
        []
    """
    skills_dir = root / "skills"
    if skill is not None and not (skills_dir / skill).is_dir():
        raise ValueError(f"no skill named {skill!r} in {skills_dir}")

    cases: list[Case] = []
    for case_file in sorted(skills_dir.glob(pattern=f"*/{CASES_DIR}/*.toml")):
        skill_name = case_file.parents[2].name
        if skill is not None and skill_name != skill:
            continue
        if case is not None and case_file.stem != case:
            continue
        cases.append(load_case(skill=skill_name, path=case_file))
    return cases
