"""Tests for the field logger, the case context and the setup."""

import logging

import pytest

from .log_format import FIELDS_ATTR
from .logs import CASE, LogLevel, get_logger, progress_prefix, setup_logging


def test_fields_and_case_reach_the_record(caplog: pytest.LogCaptureFixture) -> None:
    log = get_logger(name="evals.demo")
    token = CASE.set("demo/greet")

    try:
        with caplog.at_level(logging.INFO):
            log.info("agent started", model="m")
    finally:
        CASE.reset(token)

    [record] = caplog.records
    assert (record.getMessage(), getattr(record, FIELDS_ATTR)) == (
        "agent started",
        {"case": "demo/greet", "model": "m"},
    )


def test_no_case_field_outside_a_case(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        get_logger(name="evals.demo").info("evals started")

    assert getattr(caplog.records[0], FIELDS_ATTR) == {}


@pytest.mark.parametrize(
    ("position", "total", "shown"),
    [(7, 120, "[007/120]"), (1, 9, "[1/9]"), (25, 25, "[25/25]")],
)
def test_progress_prefix_pads_to_the_total(position: int, total: int, shown: str) -> None:
    assert progress_prefix(position=position, total=total) == shown


def test_setup_rejects_an_unknown_format() -> None:
    with pytest.raises(ValueError, match="LOG_FORMAT"):
        setup_logging(level=LogLevel.INFO, log_format="xml", color=False)
