"""Tests for the token counts and their text."""

from .cost import Usage, format_cost


def test_new_tokens_leave_out_the_cache_reads() -> None:
    usage = Usage(input_tokens=8, cache_creation_tokens=23100, cache_read_tokens=49221, output_tokens=1278)

    assert usage.new == 24386
    assert usage.total == 73607


def test_the_text_splits_the_kinds() -> None:
    usage = Usage(input_tokens=8, cache_creation_tokens=23100, cache_read_tokens=49221, output_tokens=1278)

    assert format_cost(usage=usage, usd=0.006, usd_inr=92.8) == (
        "24,386 new tokens (8 in, 23,100 cache write, 1,278 out), 49,221 cache read, $0.006, ₹0.56"
    )
