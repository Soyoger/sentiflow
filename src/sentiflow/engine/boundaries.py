"""Boundary scanning and semantic cut selection."""

import re
from collections.abc import Iterable
from dataclasses import dataclass

from ..strategies import Strategy, WindowStrategy

ProtectedSpans = tuple[tuple[int, int], ...]

_ATOM_PATTERN = re.compile(
    r"https?://[^\s]+|www\.[^\s]+|v?\d+(?:\.\d+)+(?:[-+][\w.-]+)?|\d+(?:[.,]\d+)+"
)
_SENTENCE_FINALS = frozenset(".。！？!?｡؟۔।॥።։។။།")
# Confirmed mode waits for trailing context after these marks so closing
# quotes, brackets, and a following comma stay attached to the sentence.


@dataclass(frozen=True)
class Boundary:
    """A candidate output end offset and whether it is safe to emit now."""

    end: int
    definitive: bool


class BoundaryScanner:
    """Find punctuation boundaries without changing the input buffer."""

    def __init__(self, strategy: Strategy | WindowStrategy) -> None:
        self._strategy = strategy

    def scan(
        self,
        text: str,
        *,
        first: bool,
        final: bool = False,
        protected: ProtectedSpans = (),
    ) -> list[Boundary]:
        """Return candidates in input order, excluding protected format spans.

        A candidate at the very end of the buffer is not yet definitive in
        confirmed mode because the next token may contain a closing quote or
        additional punctuation that belongs to the same sentence.
        """

        terminators = (
            self._strategy.first_terminators if first else self._strategy.rest_terminators
        )
        boundaries: list[Boundary] = []
        index = 0
        while index < len(text):
            protected_end = self._protected_end(protected, index)
            if protected_end is not None:
                index = protected_end
                continue
            char = text[index]
            if char not in terminators or not self._valid_terminator(text, index, char):
                index += 1
                continue

            end = self._boundary_end(text, index, terminators)
            definitive = (
                final
                or self._strategy.timing.value == "eager"
                or char not in _SENTENCE_FINALS
                or end < len(text)
            )
            boundaries.append(Boundary(end=end, definitive=definitive))
            index = end
        return boundaries

    def _valid_terminator(self, text: str, index: int, char: str) -> bool:
        if self._is_list_marker(text, index, char):
            return False
        previous = text[index - 1] if index else ""
        following = text[index + 1] if index + 1 < len(text) else ""
        if char == ".":
            # Decimal points, domain names, and dotted abbreviations are not
            # sentence boundaries even when '.' is a configured terminator.
            if following.isalnum():
                return False
            if self._is_abbreviation(text, index) or self._inside_url(text, index):
                return False
        if self._strategy.protect_numbers and char in ",.":
            if previous.isdigit() and following.isdigit():
                return False
        return True

    @staticmethod
    def _is_list_marker(text: str, index: int, char: str) -> bool:
        # An ordered-list marker ("1." / "1)") at line start is not a sentence
        # boundary; the marker must stay attached to the item's first sentence.
        if char not in ".)":
            return False
        if index + 1 >= len(text) or not text[index + 1].isspace():
            return False
        start = index
        while start > 0 and text[start - 1].isdigit():
            start -= 1
        if start == index:
            return False
        line_start = text.rfind("\n", 0, start) + 1
        indent = text[line_start:start]
        return indent.strip() == "" and len(indent) <= 3

    def _is_abbreviation(self, text: str, index: int) -> bool:
        start = index
        while start > 0 and (text[start - 1].isalnum() or text[start - 1] in ".-"):
            start -= 1
        word = text[start:index].lower()
        return word in self._strategy.abbreviations or word in {"a.m", "p.m"}

    @staticmethod
    def _inside_url(text: str, index: int) -> bool:
        start = index
        while start > 0 and not text[start - 1].isspace() and index - start < 256:
            start -= 1
        token = text[start:index]
        return "://" in token or token.lower().startswith("www.")

    def _boundary_end(self, text: str, index: int, terminators: frozenset[str]) -> int:
        end = index + 1
        closers = self._strategy.closers
        # Absorption is intentionally greedy: quoted sentences often arrive as
        # separate tokens for the mark, closing quote, and following comma.
        while end < len(text):
            if text[end] in terminators or text[end] in closers:
                end += 1
                continue
            break
        return end

    @staticmethod
    def _protected_end(spans: ProtectedSpans, index: int) -> int | None:
        for start, end in spans:
            if start <= index < end:
                return end
        return None


def nearest_cut(
    text: str,
    limit: int,
    boundaries: Iterable[Boundary],
    *,
    min_length: int = 0,
) -> int:
    """Prefer the closest confirmed punctuation, then whitespace, then a hard cut.

    ``limit`` is inclusive for punctuation because a boundary ending exactly at
    the configured offset is still a valid nearest cut.
    """

    punctuation = [
        boundary.end
        for boundary in boundaries
        if boundary.definitive and min_length <= boundary.end <= limit
    ]
    if punctuation:
        return max(punctuation)

    # A whitespace cut consumes the space itself, so the space must sit strictly
    # before ``limit``; otherwise ``whitespace + 1`` would exceed the hard limit.
    whitespace = max(text.rfind(" ", 0, limit), text.rfind("\n", 0, limit))
    if whitespace > 0:
        return whitespace + 1
    return limit


def atom_spans(text: str) -> ProtectedSpans:
    """Return numbers, version strings, and URLs protected by nearest cuts."""

    return tuple((match.start(), match.end()) for match in _ATOM_PATTERN.finditer(text))


def inside_spans(spans: ProtectedSpans, position: int) -> bool:
    """Return whether a cut offset falls strictly inside a protected span."""

    return any(start < position < end for start, end in spans)


__all__ = [
    "Boundary",
    "BoundaryScanner",
    "ProtectedSpans",
    "atom_spans",
    "inside_spans",
    "nearest_cut",
]
