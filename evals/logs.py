"""Logging for the evals: a logger that takes fields, the case context and the one-time setup.

Library code gets a logger with `get_logger` and never configures it. The entry point calls
`setup_logging` once.
"""

import logging
import sys
from contextvars import ContextVar
from enum import StrEnum

from .log_format import FIELDS_ATTR, JsonFormatter, TerminalFormatter

# The case being run, `skill/name`. Every line logged while it is set carries it as the `case` field.
CASE: ContextVar[str] = ContextVar("case", default="")


class LogLevel(StrEnum):
    """The log levels, as spelled on the command line and in `LOG_LEVEL`."""

    DEBUG = "debug"
    INFO = "info"
    WARN = "warn"
    ERROR = "error"


_LEVELS: dict[LogLevel, int] = {
    LogLevel.DEBUG: logging.DEBUG,
    LogLevel.INFO: logging.INFO,
    LogLevel.WARN: logging.WARNING,
    LogLevel.ERROR: logging.ERROR,
}

LOG_FORMATS: tuple[str, ...] = ("text", "json")


class FieldLogger:
    """A logger whose events are a constant message plus keyword fields.

    Example:
        >>> log = get_logger(name="evals.demo")
        >>> log.info("case started", tools=6)
    """

    def __init__(self, *, logger: logging.Logger) -> None:
        """Wrap a standard logger."""
        self._logger = logger

    def debug(self, message: str, **fields: object) -> None:
        """Log detail a developer needs."""
        self._log(level=logging.DEBUG, message=message, fields=fields)

    def info(self, message: str, **fields: object) -> None:
        """Log one significant event."""
        self._log(level=logging.INFO, message=message, fields=fields)

    def warn(self, message: str, **fields: object) -> None:
        """Log something unexpected that the code handled."""
        self._log(level=logging.WARNING, message=message, fields=fields)

    def error(self, message: str, **fields: object) -> None:
        """Log a failed operation."""
        self._log(level=logging.ERROR, message=message, fields=fields)

    def _log(self, *, level: int, message: str, fields: dict[str, object]) -> None:
        """Send an event to the standard logger, with the case of the current context."""
        case = CASE.get()
        if case:
            fields = {"case": case, **fields}
        self._logger.log(level, message, extra={FIELDS_ATTR: fields})


def get_logger(*, name: str) -> FieldLogger:
    """Get the logger of a module.

    Args:
        name: The module's `__name__`.

    Returns:
        A logger that takes keyword fields.
    """
    return FieldLogger(logger=logging.getLogger(name))


def progress_prefix(*, position: int, total: int) -> str:
    """Write the `[007/120]` that starts the message of a loop's progress line.

    Args:
        position: Where the item is in the loop, counting from 1.
        total: How many items the loop has.

    Returns:
        The position padded to the digit count of the total, a slash and the total.

    Example:
        >>> progress_prefix(position=7, total=120)
        '[007/120]'
    """
    return f"[{position:0{len(str(total))}d}/{total}]"


def setup_logging(*, level: LogLevel, log_format: str, color: bool) -> None:
    """Send every log line to standard output, once, at the entry point.

    Args:
        level: The lowest level to log.
        log_format: `text` for a terminal or `json` for one JSON object per line.
        color: Whether the `text` format uses ANSI colours. The `json` format never does.

    Raises:
        ValueError: If the format is unknown.
    """
    if log_format not in LOG_FORMATS:
        raise ValueError(f"unknown log format {log_format!r}, set LOG_FORMAT to one of {', '.join(LOG_FORMATS)}")

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(JsonFormatter() if log_format == "json" else TerminalFormatter(color=color))

    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(_LEVELS[level])
