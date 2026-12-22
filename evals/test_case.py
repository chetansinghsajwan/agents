"""Tests for loading case files."""

from pathlib import Path

import pytest

from .case import AssertionKind, load_case


def write(*, path: Path, text: str) -> Path:
    """Write a case file and return it."""
    path.write_text(data=text, encoding="utf-8")
    return path


def test_loads_a_full_case(tmp_path: Path) -> None:
    file = write(
        path=tmp_path / "full.toml",
        text="""prompt = "p"
tools = ["Read", "Bash"]
timeout_s = 9

[[fixtures]]
path = "a/b.txt"
content = "x"

[[assertions]]
type = "file_contains"
path = "a/b.txt"
value = "x"
""",
    )

    case = load_case(skill="demo", path=file)

    assert (case.skill, case.name, case.tools, case.timeout_s) == (
        "demo",
        "full",
        ("Read", "Bash"),
        9,
    )
    assert case.fixtures[0].path == "a/b.txt"
    assert case.assertions[0].kind is AssertionKind.FILE_CONTAINS


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("not toml [", "invalid TOML"),
        ('[[assertions]]\ntype = "contains"\nvalue = "x"\n', "`prompt` is required"),
        ('prompt = "p"\n', "at least one"),
        ('prompt = "p"\n[[assertions]]\ntype = "nope"\n', "unknown assertion type"),
        ('prompt = "p"\n[[assertions]]\ntype = "contains"\n', "needs `value`"),
        ('prompt = "p"\n[[assertions]]\ntype = "tool_used"\n', "needs `value`"),
        ('prompt = "p"\n[[assertions]]\ntype = "file_exists"\n', "needs `path`"),
        (
            'prompt = "p"\n[[assertions]]\ntype = "file_contains"\npath = "f"\n',
            "needs `path` and `value`",
        ),
        (
            'prompt = "p"\n[[fixtures]]\npath = "f"\n[[assertions]]\ntype = "contains"\nvalue = "x"\n',
            "fixture needs",
        ),
    ],
)
def test_rejects_a_bad_case(tmp_path: Path, text: str, message: str) -> None:
    file = write(path=tmp_path / "bad.toml", text=text)

    with pytest.raises(ValueError, match=message):
        load_case(skill="demo", path=file)


def test_a_skill_assertion_defaults_to_the_skill_under_test(tmp_path: Path) -> None:
    file = write(
        path=tmp_path / "trigger.toml",
        text=(
            'prompt = "p"\n[[assertions]]\ntype = "skill_loaded"\n'
            '[[assertions]]\ntype = "skill_not_loaded"\nvalue = "other"\n'
        ),
    )

    loaded, not_loaded = load_case(skill="demo", path=file).assertions

    assert (loaded.value, not_loaded.value) == ("demo", "other")
