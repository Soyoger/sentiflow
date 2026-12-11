"""Base interface for incremental format parsers."""

from abc import ABC, abstractmethod


class FormatParser(ABC):
    """Track format state without deciding final split positions."""

    @property
    @abstractmethod
    def atomic(self) -> bool:
        """Whether the parser is currently inside an unsplittable block."""

    @abstractmethod
    def feed(self, text: str) -> None:
        """Consume incremental text."""

    @abstractmethod
    def flush(self) -> None:
        """Finalize parser state at end of stream."""

    @abstractmethod
    def reset(self) -> None:
        """Reset parser state for reuse."""

    def compact(self, consumed: int) -> None:
        """Discard consumed input when the engine emits a segment.

        Stateless parsers need no bookkeeping. Stateful parsers must override
        this hook so protected offsets stay relative to the pending buffer.
        """

        del consumed

    def protected_spans(self) -> tuple[tuple[int, int], ...]:
        """Return input offsets that must not be split by the engine.

        Spans are half-open ranges relative to the current pending buffer. The
        default empty tuple keeps plain-text parsers free of special cases.
        """

        return ()


__all__ = ["FormatParser"]
