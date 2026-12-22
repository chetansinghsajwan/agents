"""Token counts and money for a run: what the agent used, in tokens, dollars and rupees."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Usage:
    """The tokens a model call used, as Claude Code reports them.

    Attributes:
        input_tokens: Prompt tokens that were not cached.
        cache_creation_tokens: Prompt tokens written to the cache.
        cache_read_tokens: Prompt tokens read from the cache.
        output_tokens: Tokens the model wrote.
    """

    input_tokens: int = 0
    cache_creation_tokens: int = 0
    cache_read_tokens: int = 0
    output_tokens: int = 0

    @property
    def total(self) -> int:
        """All tokens, whichever kind."""
        return self.new + self.cache_read_tokens

    @property
    def new(self) -> int:
        """The tokens that were not read back from the cache: the real size of the work.

        Each turn of an agent re-sends the whole conversation, and the cached part is counted again as a
        cache read, so `cache_read_tokens` grows with the number of turns, not with the amount of work.
        """
        return self.input_tokens + self.cache_creation_tokens + self.output_tokens

    def __add__(self, other: "Usage") -> "Usage":
        """Add two usages field by field."""
        return Usage(
            input_tokens=self.input_tokens + other.input_tokens,
            cache_creation_tokens=self.cache_creation_tokens + other.cache_creation_tokens,
            cache_read_tokens=self.cache_read_tokens + other.cache_read_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
        )


def usage_from_reply(*, reply: dict) -> Usage:
    """Read the token counts out of a Claude Code JSON reply.

    Args:
        reply: The parsed `--output-format json` reply.

    Returns:
        The usage, with zero for any count the reply lacks.

    Example:
        >>> usage_from_reply(reply={"usage": {"input_tokens": 2, "output_tokens": 81}}).total
        83
    """
    raw = reply.get("usage") or {}
    return Usage(
        input_tokens=int(raw.get("input_tokens", 0)),
        cache_creation_tokens=int(raw.get("cache_creation_input_tokens", 0)),
        cache_read_tokens=int(raw.get("cache_read_input_tokens", 0)),
        output_tokens=int(raw.get("output_tokens", 0)),
    )


def format_cost(*, usage: Usage, usd: float, usd_inr: float | None) -> str:
    """Write a cost as tokens, dollars and rupees, with the cache reads apart from the new tokens.

    Args:
        usage: The tokens used.
        usd: The cost in US dollars.
        usd_inr: Rupees per US dollar, or None when no rate is known, which leaves the rupees out.

    Returns:
        For example `24,386 new tokens (8 in, 23,100 cache write, 1,278 out), 49,221 cache read, $0.092, ₹8.74`.

    Example:
        >>> format_cost(usage=Usage(input_tokens=17400), usd=0.092, usd_inr=95.0)
        '17,400 new tokens (17,400 in, 0 cache write, 0 out), 0 cache read, $0.092, ₹8.74'
        >>> format_cost(usage=Usage(output_tokens=5, cache_read_tokens=9), usd=0.5, usd_inr=None)
        '5 new tokens (0 in, 0 cache write, 5 out), 9 cache read, $0.500'
    """
    text = (
        f"{usage.new:,} new tokens ({usage.input_tokens:,} in, {usage.cache_creation_tokens:,} cache write, "
        f"{usage.output_tokens:,} out), {usage.cache_read_tokens:,} cache read, ${usd:.3f}"
    )
    return text if usd_inr is None else f"{text}, ₹{usd * usd_inr:.2f}"
