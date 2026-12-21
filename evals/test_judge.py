"""Tests for reading the judge's reply."""

import pytest

from .judge import parse_verdict


def test_reads_json_wrapped_in_prose() -> None:
    assert parse_verdict(text='Sure.\n```json\n{"pass": false, "reason": "no"}\n```') == (
        False,
        "no",
    )


@pytest.mark.parametrize("text", ["no json here", "{not json}", '{"reason": "x"}', '{"pass": "yes"}'])
def test_rejects_a_reply_without_a_boolean_pass(text: str) -> None:
    with pytest.raises(ValueError, match="judge"):
        parse_verdict(text=text)
