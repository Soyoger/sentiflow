"""Public enum definitions for SentiFlow."""

from enum import Enum


class Timing(str, Enum):
    """Confirmation policy for sentence-final boundaries."""

    CONFIRMED = "confirmed"  # Wait for trailing context after a final mark.
    EAGER = "eager"  # Emit immediately when a configured terminator is seen.


class WindowCut(str, Enum):
    """How a split position is chosen after a window triggers."""

    DIRECT = "direct"  # Cut at the calculated offset without adjustment.
    NEAREST = "nearest"  # Prefer nearby punctuation or whitespace.


class WindowMode(str, Enum):
    """How multiple window dimensions are combined."""

    ANY = "any"  # Trigger when one configured dimension is satisfied.
    ALL = "all"  # Trigger only when every configured dimension is satisfied.


class StreamFormat(str, Enum):
    """Supported input formats."""

    PLAIN = "plain"  # No format-specific atomic blocks.
    MARKDOWN = "markdown"  # Protect fenced and inline code spans.


class StreamMode(str, Enum):
    """Supported output modes."""

    SENTENCE = "sentence"  # Emit at strategy boundaries.
    BLOCK = "block"  # Prefer blank-line-separated blocks.


class StreamState(str, Enum):
    """Lifecycle state of a stream instance."""

    EMPTY = "empty"  # Ready for input with no pending text.
    BUFFERING = "buffering"  # Holding text for a future boundary.
    CLOSED = "closed"  # Terminal state; create a new stream.
    ERROR = "error"  # Recovery requires reset() or close().


__all__ = [
    "StreamFormat",
    "StreamMode",
    "StreamState",
    "Timing",
    "WindowCut",
    "WindowMode",
]
