"""Tests for the log formatters."""

import json
import logging

import pytest

from .log_format import FIELDS_ATTR, JsonFormatter, TerminalFormatter


def make_record(*, name: str = "evals.x", level: int = logging.INFO, fields: dict | None = None) -> logging.LogRecord:
    """A record at time zero, carrying the given fields."""
    record = logging.LogRecord(name, level, "f", 1, "case started", None, None)
    record.created = 0
    setattr(record, FIELDS_ATTR, fields or {})
    return record


@pytest.mark.parametrize(
    ("level", "shown"),
    [(logging.DEBUG, "DEBUG"), (logging.INFO, "INFO "), (logging.WARNING, "WARN "), (logging.ERROR, "ERROR")],
)
def test_level_is_padded_to_five_characters(level: int, shown: str) -> None:
    line = TerminalFormatter().format(make_record(level=level))

    assert line.startswith(f"1970-01-01 00:00:00 {shown} ")


def test_logger_name_is_cut_to_20_characters_and_padded_to_22() -> None:
    long_name = TerminalFormatter().format(make_record(name="evals." + "x" * 30))
    short_name = TerminalFormatter().format(make_record(name="evals.x"))

    assert long_name.endswith(f" {'evals.' + 'x' * 14}: case started")
    assert short_name.index("case started") == len("1970-01-01 00:00:00 INFO  ") + 22


def test_fields_follow_the_message() -> None:
    line = TerminalFormatter().format(make_record(fields={"case": "a/b", "tools": ["Read"], "timeout_s": 9}))

    assert line.endswith('case started case="a/b" tools=["Read"] timeout_s=9')


def test_color_wraps_the_level_and_keeps_the_columns() -> None:
    plain = TerminalFormatter().format(make_record(level=logging.ERROR))
    colored = TerminalFormatter(color=True).format(make_record(level=logging.ERROR))

    assert "\033[1;31mERROR\033[0m" in colored
    for code in ("\033[90m", "\033[0m", "\033[1;31m"):
        colored = colored.replace(code, "")
    assert colored == plain


def test_json_line_has_the_house_keys() -> None:
    line = json.loads(JsonFormatter().format(make_record(level=logging.WARNING, fields={"error": "boom"})))

    assert line == {
        "timestamp": "1970-01-01T00:00:00Z",
        "level": "warn",
        "message": "case started",
        "error": "boom",
    }
