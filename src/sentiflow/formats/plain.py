"""Stateless parser for plain text."""

from .base import FormatParser


class PlainFormatParser(FormatParser):
    """Plain text has no atomic blocks or format state."""

    @property
    def atomic(self) -> bool:
        return False

    def feed(self, text: str) -> None:
        """Accept text without maintaining format state."""

    def flush(self) -> None:
        """No format state needs finalization."""

    def reset(self) -> None:
        """No format state needs resetting."""


__all__ = ["PlainFormatParser"]
