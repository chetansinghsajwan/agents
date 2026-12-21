"""Formatters that turn a log record into one terminal line or one JSON line."""

import json
import logging
from datetime import UTC, datetime

# The record attribute that carries the event's fields, set by `FieldLogger`.
FIELDS_ATTR: str = "fields"

_LEVEL_WIDTH: int = 5
_LOGGER_NAME_LENGTH: int = 20
_LOGGER_COLUMN_WIDTH: int = 22

# The names of the log levels as the house format spells them.
_LEVEL_NAMES: dict[str, str] = {"WARNING": "WARN"}

# ANSI colours of the terminal format: the level, and a dim grey for the parts that are not the news.
_LEVEL_COLORS: dict[str, str] = {
    "DEBUG": "\033[36m",
    "INFO": "\033[32m",
    "WARN": "\033[33m",
    "ERROR": "\033[1;31m",
}
_DIM: str = "\033[90m"
_RESET: str = "\033[0m"


def _paint(*, text: str, color: str, enabled: bool) -> str:
    """Wrap text in an ANSI colour, or return it as it is when colour is off."""
    return f"{color}{text}{_RESET}" if enabled else text


def _level_name(*, record: logging.LogRecord) -> str:
    """Return the level of a record as upper case, with WARNING shortened to WARN."""
    return _LEVEL_NAMES.get(record.levelname, record.levelname)


def _fields(*, record: logging.LogRecord) -> dict[str, object]:
    """Return the fields of the event a record carries, empty for a record from other code."""
    return getattr(record, FIELDS_ATTR, {})


def _moment(*, record: logging.LogRecord) -> datetime:
    """Return the time of a record in UTC."""
    return datetime.fromtimestamp(record.created, tz=UTC)


class TerminalFormatter(logging.Formatter):
    """Writes `2026-08-12 09:27:14 DEBUG evals.runner:    case started case="a/b"`, with fixed-width columns.

    The timestamp, logger name and field names are dim grey and the level is coloured, when `color` is on.
    Padding is applied before the colour codes, so the columns line up either way.

    Example:
        >>> record = logging.LogRecord("evals.x", logging.INFO, "f", 1, "case started", None, None)
        >>> record.created = 0
        >>> setattr(record, FIELDS_ATTR, {"case": "a/b", "tools": 6})
        >>> TerminalFormatter().format(record)
        '1970-01-01 00:00:00 INFO  evals.x:              case started case="a/b" tools=6'
    """

    def __init__(self, *, color: bool = False) -> None:
        """Create the formatter.

        Args:
            color: Whether to colour the line with ANSI codes.
        """
        super().__init__()
        self._color = color

    def format(self, record: logging.LogRecord) -> str:
        """Format one record as a single line."""
        paint = self._color
        timestamp = _paint(text=_moment(record=record).strftime("%Y-%m-%d %H:%M:%S"), color=_DIM, enabled=paint)
        name = _level_name(record=record)
        level = _paint(text=name.ljust(_LEVEL_WIDTH), color=_LEVEL_COLORS.get(name, ""), enabled=paint)
        logger = _paint(
            text=f"{record.name[:_LOGGER_NAME_LENGTH]}:".ljust(_LOGGER_COLUMN_WIDTH), color=_DIM, enabled=paint
        )
        fields = "".join(
            f" {_paint(text=key + '=', color=_DIM, enabled=paint)}{json.dumps(obj=value, default=str)}"
            for key, value in _fields(record=record).items()
        )
        return f"{timestamp} {level} {logger}{record.getMessage()}{fields}"


class JsonFormatter(logging.Formatter):
    """Writes one JSON object per line with `timestamp`, `level`, `message` and the event's fields.

    Example:
        >>> record = logging.LogRecord("evals.x", logging.WARNING, "f", 1, "judge failed", None, None)
        >>> record.created = 0
        >>> setattr(record, FIELDS_ATTR, {"error": "boom"})
        >>> JsonFormatter().format(record)
        '{"timestamp": "1970-01-01T00:00:00Z", "level": "warn", "message": "judge failed", "error": "boom"}'
    """

    def format(self, record: logging.LogRecord) -> str:
        """Format one record as a single JSON line."""
        line = {
            "timestamp": _moment(record=record).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": _level_name(record=record).lower(),
            "message": record.getMessage(),
            **_fields(record=record),
        }
        return json.dumps(obj=line, default=str)
