"""Registry mapping stream formats to parser factories."""

from collections.abc import Callable

from ..enums import StreamFormat
from ..errors import FormatNotFoundError
from .base import FormatParser

FormatParserFactory = Callable[[], FormatParser]


def _format_key(format_value: StreamFormat | str) -> str:
    """Normalize enum and string formats to the same registry key."""

    if isinstance(format_value, StreamFormat):
        return format_value.value
    if not isinstance(format_value, str) or not format_value.strip():
        raise TypeError("format must be a non-empty string or StreamFormat")
    return format_value.strip()


class FormatRegistry:
    """Keep format parsing open for extension without changing stream classes."""

    def __init__(self) -> None:
        self._factories: dict[str, FormatParserFactory] = {}

    def register(self, format_value: StreamFormat | str, factory: FormatParserFactory) -> None:
        """Register a parser factory without silently replacing existing formats."""

        format_key = _format_key(format_value)
        if not callable(factory):
            raise TypeError("factory must be callable")
        if format_key in self._factories:
            raise ValueError(f"format already registered: {format_key}")
        self._factories[format_key] = factory

    def create(self, format_value: StreamFormat | str) -> FormatParser:
        """Create a fresh parser for the requested format."""

        format_key = _format_key(format_value)
        try:
            factory = self._factories[format_key]
        except KeyError as exc:
            raise FormatNotFoundError(f"no parser registered for format: {format_key}") from exc
        return factory()


__all__ = ["FormatParserFactory", "FormatRegistry"]
