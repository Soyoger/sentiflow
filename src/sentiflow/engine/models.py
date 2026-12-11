"""Internal engine value objects."""

from dataclasses import dataclass
from enum import Enum


class SplitReason(str, Enum):
    """Reason why the engine emitted a segment."""

    PUNCTUATION = "punctuation"
    LENGTH = "length"
    WINDOW = "window"
    TIMEOUT = "timeout"
    HARD_LIMIT = "hard_limit"
    BLOCK = "block"
    FLUSH = "flush"


@dataclass(frozen=True)
class CandidateBoundary:
    """Potential split position discovered by a boundary scanner."""

    position: int
    kind: str
    terminator: str
    closer_end: int | None = None


@dataclass(frozen=True)
class SplitEvent:
    """Internal event emitted for observability and metadata."""

    text: str
    reason: SplitReason
    start: int
    end: int


__all__ = ["CandidateBoundary", "SplitEvent", "SplitReason"]
