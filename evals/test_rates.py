"""Tests for fetching the exchange rate, against `file:` URLs so no network is used."""

from pathlib import Path

import pytest

from .rates import RateError, fetch_usd_inr


def serve(*, tmp_path: Path, body: str) -> str:
    """Write a reply to a file and return its `file:` URL."""
    file = tmp_path / "rate.json"
    file.write_text(data=body, encoding="utf-8")
    return file.as_uri()


def test_reads_the_rate_and_its_date(tmp_path: Path) -> None:
    url = serve(tmp_path=tmp_path, body='{"date": "2026-12-21", "rates": {"INR": 92.38}}')

    rate = fetch_usd_inr(url=url)

    assert (rate.usd_inr, rate.as_of) == (92.38, "2026-12-21")
    assert rate.describe() == "1 USD = 92.38 INR (frankfurter.dev, 2026-12-21)"


@pytest.mark.parametrize(
    "body",
    ["not json", '{"date": "2026-12-21"}', '{"date": "2026-12-21", "rates": {"INR": 0}}', '{"rates": {"INR": 90}}'],
)
def test_rejects_a_bad_reply(tmp_path: Path, body: str) -> None:
    with pytest.raises(RateError):
        fetch_usd_inr(url=serve(tmp_path=tmp_path, body=body))


def test_reports_an_unreachable_source(tmp_path: Path) -> None:
    with pytest.raises(RateError, match="cannot fetch"):
        fetch_usd_inr(url=(tmp_path / "missing.json").as_uri())
