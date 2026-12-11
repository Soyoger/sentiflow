"""Protocols implemented by streaming engines."""

from collections.abc import Callable
from typing import Protocol, runtime_checkable

# A counter maps arbitrary text to a non-negative token estimate. The default
# engine falls back to feed counts when no content-aware counter is supplied.
TokenCounter = Callable[[str], int]


@runtime_checkable
class StreamingEngine(Protocol):
    """Contract shared by synchronous streaming engine implementations."""

    def feed(self, chunk: str) -> list[str]:
        """Append input and return completed segments."""

    def flush(self) -> list[str]:
        """Return remaining text and reset the buffer."""

    def flush_due(self) -> list[str]:
        """Return segments whose time threshold has elapsed."""

    def reset(self) -> None:
        """Clear all internal state."""

    @property
    def buffered_chars(self) -> int:
        """Return the number of buffered characters."""


__all__ = ["StreamingEngine", "TokenCounter"]
