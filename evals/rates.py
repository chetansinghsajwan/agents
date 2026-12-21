"""The USD to INR exchange rate, fetched when a run starts so no rate is hardcoded."""

import json
import ssl
import urllib.error
import urllib.request
from dataclasses import dataclass

import certifi

from .logs import get_logger

log = get_logger(name=__name__)

# Frankfurter serves the European Central Bank's reference rates. It needs no key and has no INR gap.
RATE_URL: str = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR"

_TIMEOUT_S: int = 10


class RateError(RuntimeError):
    """The exchange rate could not be fetched or read."""


@dataclass(frozen=True)
class Rate:
    """Rupees per US dollar, and where the number came from.

    Attributes:
        usd_inr: Rupees per US dollar.
        as_of: The date the rate is for, empty when the user gave the rate.
        source: Where the rate came from.
    """

    usd_inr: float
    as_of: str
    source: str

    def describe(self) -> str:
        """Write the rate for a report.

        Example:
            >>> Rate(usd_inr=92.38, as_of="2026-12-21", source="frankfurter.dev").describe()
            '1 USD = 92.38 INR (frankfurter.dev, 2026-12-21)'
            >>> Rate(usd_inr=90.0, as_of="", source="--usd-inr").describe()
            '1 USD = 90.00 INR (--usd-inr)'
        """
        origin = f"{self.source}, {self.as_of}" if self.as_of else self.source
        return f"1 USD = {self.usd_inr:.2f} INR ({origin})"


def fetch_usd_inr(*, url: str = RATE_URL) -> Rate:
    """Fetch today's USD to INR rate.

    Args:
        url: The rate API to ask. A `file:` URL works too, for tests.

    Returns:
        The rate with the date it is for.

    Raises:
        RateError: If the request fails or the reply has no positive INR rate.
    """
    log.info("exchange rate fetch started", url=url)
    # The uv-managed Python has no system certificate store, so it trusts certifi's bundle.
    context = ssl.create_default_context(cafile=certifi.where())
    try:
        with urllib.request.urlopen(url=url, timeout=_TIMEOUT_S, context=context) as response:  # nosemgrep
            reply = json.loads(s=response.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RateError(f"cannot fetch the exchange rate from {url}: {error}") from error

    try:
        usd_inr = float(reply["rates"]["INR"])
        as_of = str(reply["date"])
    except (KeyError, TypeError, ValueError) as error:
        raise RateError(f"the exchange rate reply from {url} has no INR rate and date: {reply!r}") from error
    if usd_inr <= 0:
        raise RateError(f"the exchange rate from {url} is not positive: {usd_inr}")

    return Rate(usd_inr=usd_inr, as_of=as_of, source="frankfurter.dev")
